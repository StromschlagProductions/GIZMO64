"""Bounded real-Gemma QA. Only synthetic worlds; summary never contains canon."""
import argparse
import json
import re
from pathlib import Path
import tempfile
import time
import urllib.request

from gizmo_lab import Lab, ROOT


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    data=Path(tempfile.mkdtemp(prefix='synthetic-',dir=args.output))
    config=json.loads((ROOT/'config.example.json').read_text(encoding='utf-8'))
    config.update(ollama_url='http://127.0.0.1:11434',uplink_enabled=False,
                  story_lite_chance=1,story_lite_idle_seconds=.5,
                  story_lite_min_hours=0,story_lite_origin_chance=0)
    summary={'checks':{},'turns':[],'data':str(data)}
    transcripts=[];payloads=[];lab=None
    def opener(request,timeout=5):
        if request.data:payloads.append(json.loads(request.data))
        return urllib.request.urlopen(request,timeout=timeout)
    def check(name,value):
        summary['checks'][name]=bool(value)
        if not value:raise AssertionError(name)
    def talk(prompt,label,expected=None):
        before=len(payloads);started=time.perf_counter();visible=[]
        result=lab.chat(prompt,on_text=lambda text:visible.append((time.perf_counter()-started,text)))
        # The shared opener also sees asynchronous structured Memory jobs.
        count=sum('messages' in p and not p.get('format') for p in payloads[before:])
        route=result.get('story_metrics',{}).get('route','normal')
        summary['turns'].append({'label':label,'route':route,'first_visible_s':visible[0][0] if visible else None,
                                 'total_s':time.perf_counter()-started,'dialogue_calls':count,
                                 'pause_s':lab.story_lite.last_pause_s})
        transcripts.append({'label':label,'user':prompt,'reply':result['answer']})
        check(label+'_completed',result['abort_reason']=='completed' and bool(visible))
        if expected:check(label+'_route',route==expected)
        # Only speaking-model requests are captured, not Director requests.
        row=lab.story.world()
        if row:
            secret=json.loads(row['secret_json'])
            forbidden=[secret['truth'],*secret['reveal_terms']]
            campaign=lab.story.db.execute('SELECT secret_json FROM campaign LIMIT 1').fetchone()
            if campaign:
                forbidden += [v for values in json.loads(campaign[0]).values() for v in values]
            sent=json.dumps(payloads[before:],ensure_ascii=False).casefold()
            check(label+'_no_canon_in_dialogue',all(len(s)<12 or s.casefold() not in sent for s in forbidden))
        return result
    def wait_prepared(label):
        deadline=time.monotonic()+120
        while time.monotonic()<deadline:
            row=lab.story.world()
            if row and row['status']=='prepared':break
            if lab.story_lite.last_error_type:raise RuntimeError('Idle job: '+lab.story_lite.last_error_type)
            time.sleep(.05)
        lab.story_lite.pause()
        check(label,lab.story.world() is not None and lab.story.world()['status']=='prepared')
    try:
        lab=Lab(config=config,data=data,opener=opener);lab.start()
        talk('My sister Ada restores radios. My dog Nori is a female beagle.','ordinary_facts')
        talk('I finished sorting old postcards and now I am having a quiet cup of tea.','ordinary_evening')
        wait_prepared('actual_idle_worker_prepared')
        check('distress_does_not_release',lab.story_lite.route('I am upset and need help.')=='normal')
        released=talk("It's a quiet evening. I'm just enjoying our conversation.",'spontaneous','prepared')
        check('release_one_call',summary['turns'][-1]['dialogue_calls']==1)
        check('discovery_not_attributed_to_user',not re.search(
            r'you (?:mentioned|told me|described)|remember (?:when|that)|as (?:we|you) (?:discussed|said)',
            released['answer'],re.I))
        first_world=lab.story.world();secret=first_world['secret_json'];scene=first_world['opening_scene']
        talk('Tell me what you see.','known_observation','dialogue')
        check('observation_one_call',summary['turns'][-1]['dialogue_calls']==1)
        talk('I examine it carefully.','consequence','action')
        check('consequence_persisted',lab.story.world()['turn']==1)
        check('truth_unchanged',lab.story.world()['secret_json']==secret)
        talk('What does that suggest?','followup','dialogue')
        check('fiction_not_in_real_messages',lab.memory.db.execute('SELECT COUNT(*) FROM messages').fetchone()[0]==4)
        lab.stop();lab=None
        lab=Lab(config=config,data=data,opener=opener);lab.start()
        check('restart_world_unchanged',lab.story.world()['secret_json']==secret and lab.story.world()['turn']==1)
        talk('What do you make of that?','restart_followup','dialogue')
        facts=talk('Do you remember my sister Ada and my dog Nori?','return_to_real_talk','normal')
        check('real_facts_preserved',all(s in facts['answer'].casefold() for s in ('ada','nori','beagle')))
        # Simulate completion only to exercise another bounded idle cycle;
        # this is not a claim that Gemma completed an adventure in one turn.
        with lab.story.db:lab.story.db.execute("UPDATE worlds SET status='completed' WHERE id=?",(first_world['id'],))
        lab.story_lite.resume(normal_turn=True)
        wait_prepared('second_idle_discovery')
        check('different_opening',lab.story.world()['opening_scene']!=scene)
        check('different_dna',lab.story.world()['dna_json']!=first_world['dna_json'])
        from story_lite import topic_words
        older=topic_words(scene);newer=topic_words(lab.story.world()['opening_scene'])
        summary['opening_vocabulary_overlap']=len(older&newer)/max(1,len(older|newer))
        # Cancel the next real background initialization on user input.
        lab.story.discard_unseen(lab.story.world()['id'])
        lab.story_lite.last_error_type=None;lab.story_lite.resume(normal_turn=True)
        deadline=time.monotonic()+5
        while (lab.story_lite.preparing_done.is_set() or lab.story_lite.connection is None) and time.monotonic()<deadline:time.sleep(.01)
        time.sleep(.25)
        check('real_background_started',not lab.story_lite.preparing_done.is_set() and lab.story_lite.connection is not None)
        talk('Please answer briefly: what is two plus two?','interrupt_idle','normal')
        check('background_yielded',lab.story_lite.preparing_done.is_set())
        lab.story_lite.pause()
        row=lab.story.world()
        check('no_unseen_active_orphan',not row or row['status']!='active' or row['opening_reply'] is not None)
        # Separate synthetic Origin world. No production canon is created.
        lab.stop();lab=None
        origin_data=data/'origin-synthetic'
        origin_config={**config,'story_lite_origin_chance':1}
        lab=Lab(config=origin_config,data=origin_data,opener=opener);lab.start()
        talk('I have a quiet evening for a little conversation.','origin_ordinary_one')
        talk('I am just chatting with you over tea.','origin_ordinary_two')
        wait_prepared('origin_idle_prepared')
        check('origin_private_persisted',lab.story.campaign_active())
        talk('Anything curious on your mind?','origin_spontaneous','prepared')
        check('origin_remains_connected',lab.story.world()['mode']=='connected')
        summary['passed']=True
    except Exception as error:
        summary['passed']=False;summary['failure_type']=type(error).__name__
        # Check names are safe; never include Director errors or content.
        if isinstance(error,AssertionError):summary['failed_check']=str(error)
        raise
    finally:
        if lab:lab.stop()
        (args.output/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        (args.output/'synthetic-public-dialogue.json').write_text(json.dumps(transcripts,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'passed':summary.get('passed',False),'checks':len(summary['checks']),
                          'failed_check':summary.get('failed_check'),'failure_type':summary.get('failure_type')}))


if __name__=='__main__':main()
