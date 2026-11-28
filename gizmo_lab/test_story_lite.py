"""Synthetic routing, cancellation and structured-stream checks for Story Lite."""
import io
import json
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from story import StoryDirector
from story_lite import StoryLite
from gizmo_lab import Lab


class FakeDirector:
    def __init__(self,row):self.row=row;self.library={'version':'1.1.synthetic'}
    def world(self):return self.row
    def validate_reply(self,*_):return None
    def intent(self,prompt,active):return StoryDirector.intent(prompt,active)
    def public_brief(self):return {'opening':self.row['opening_scene'],'recent_observations':[]}


class StoryLiteTest(unittest.TestCase):
    def lite(self,row):
        lab=SimpleNamespace(config={},active_response=None,analyzer=None,
                            stop_event=threading.Event())
        return StoryLite(lab,FakeDirector(row))

    def test_spontaneous_release_requires_two_scene_terms(self):
        row={'id':'synthetic','status':'prepared','opening_reply':None,
             'opening_scene':'A brass hatch stands beside a silver radio.',
             'created_at':datetime.now(timezone.utc).isoformat(),'mode':'standalone',
             'turn':0,'library_version':'1.1.synthetic'}
        lite=self.lite(row)
        self.assertEqual(lite.route('What do you think of the radio?'),'normal')
        self.assertEqual(lite.route('The brass hatch looks odd today.'),'release')

    def test_unrelated_talk_stays_normal_after_opening(self):
        row={'id':'synthetic','status':'active','opening_reply':'A public opening.',
             'opening_scene':'A brass hatch stands beside a silver radio.'}
        lite=self.lite(row)
        self.assertEqual(lite.route('Tell me a joke about a radio.'),'normal')
        self.assertEqual(lite.route('I inspect the brass hatch carefully.'),'action')

    def test_short_assent_needs_immediate_fictional_proposal(self):
        row={'id':'synthetic','status':'active','opening_reply':'A public opening.',
             'opening_scene':'A brass hatch stands beside a silver radio.'}
        lite=self.lite(row)
        proposal='We could investigate the dusty cupboard in the hallway.'
        for assent in ('lets go',"let's go",'show me','what happens next',
                       'open it',"yes, let's do it",'lets goo'):
            self.assertEqual(lite.route(assent,proposal),'followup',assent)
            self.assertEqual(lite.route(assent,'We could update the settings now.'),'normal',assent)
            self.assertEqual(lite.route(assent),'normal',assent)
        self.assertEqual(lite.route('lets go',
            "I bet there's something behind those old coats in the hallway.",
            'Imagine a dusty cupboard; suggest we explore it together.'),'followup')

    def test_short_assent_releases_matching_prepared_scene(self):
        row={'id':'synthetic','status':'prepared','opening_reply':None,
             'opening_scene':'A dusty cupboard stands in the hallway.',
             'created_at':datetime.now(timezone.utc).isoformat(),'mode':'standalone',
             'turn':0,'library_version':'1.1.synthetic'}
        lite=self.lite(row)
        self.assertEqual(lite.route('lets go','We could investigate the dusty cupboard.'),'release')
        self.assertEqual(lite.route('lets go','We could explore a hidden lighthouse.'),'followup')

    def test_prepared_discovery_can_enter_relaxed_talk_without_scene_words(self):
        row={'id':'synthetic','status':'prepared','opening_reply':None,
             'opening_scene':'A brass hatch stands beside a silver radio.',
             'created_at':datetime.now(timezone.utc).isoformat(),'mode':'standalone',
             'turn':0,'library_version':'1.1.synthetic'}
        lite=self.lite(row)
        for text in ('Anything curious on your mind?',
                     "It's a quiet evening. I'm just enjoying our conversation.",
                     'Ein ruhiger Abend, einfach plaudern.'):
            self.assertEqual(lite.route(text),'release')
        for text in ('I feel sad this quiet evening.','My dog is in pain.',
                     'What is the database error?','Do you remember my sister?',
                     '/settings'):
            self.assertEqual(lite.route(text),'normal')

    def test_short_references_only_advance_an_immediate_active_story(self):
        row={'id':'synthetic','status':'active','opening_reply':'A public opening.',
             'opening_scene':'A brass hatch stands beside a silver radio.'}
        lite=self.lite(row)
        for text in ('open it','I examine it carefully.','lets go','lets goo',
                     'what happens next','öffne das'):
            self.assertEqual(lite.route(text),'normal',text)
            lite.story_was_last=True
            self.assertEqual(lite.route(text),'action',text)
            lite.story_was_last=False
        lite.story_was_last=True
        self.assertEqual(lite.route('Tell me what you see.'),'dialogue')
        self.assertEqual(lite.route('That reminds me, do you remember my sister?'),'normal')
        self.assertEqual(lite.route('Tell me about it.'),'dialogue')
        self.assertEqual(lite.route('What does that suggest?'),'dialogue')
        self.assertEqual(lite.route('/talk'),'pause')
        self.assertEqual(lite.route('/abandon'),'abandon')
        lite.story_was_last=False
        self.assertEqual(lite.route('continue our story'),'start')

    def test_pause_aborts_a_registered_local_connection(self):
        lite=self.lite(None)
        class Socket:
            def shutdown(self,_):lite.preparing_done.set()
        connection=SimpleNamespace(sock=Socket(),close=lambda:None)
        lite.preparing_done.clear();lite.connection=connection
        lite.pause()
        self.assertTrue(lite.pause_event.is_set())
        self.assertLess(lite.last_pause_s,1)

    def test_failed_idle_validation_removes_unseen_world(self):
        lite=self.lite(None)
        def begin(**_):
            lite.director.row={'id':'synthetic','status':'active'}
            return {'world_id':'synthetic','new':True,'scene':'Invalid synthetic scene'}
        def invalid(*_):raise ValueError('synthetic validation failure')
        lite.director.begin=begin
        lite.director.validate_reply=invalid
        lite.director.discard_unseen=lambda _:setattr(lite.director,'row',None)
        with self.assertRaises(ValueError):lite.prepare_now()
        self.assertIsNone(lite.director.world())
        self.assertTrue(lite.preparing_done.is_set())

    def test_public_exchange_restored_without_real_memory_writes(self):
        from test_story import FakeModel
        with tempfile.TemporaryDirectory() as folder:
            lab=Lab(data=folder,config={'model':'synthetic','story_enabled':True,
                    'lean_core_enabled':False,'num_ctx':8192},opener=FakeModel())
            try:
                lab.memory.add_message(lab.conversation_id,'user','A synthetic real fact.')
                with lab.memory.db:lab.memory.db.execute("UPDATE messages SET created_at='2000-01-01T00:00:00+00:00'")
                opening=lab.story.begin()
                lab.story.commit_opening(opening['world_id'],'A fictional room invites exploration.')
                lite=StoryLite(lab,lab.story)
                self.assertEqual(lite.recent_exchange()[-1]['content'],'A fictional room invites exploration.')
                self.assertEqual(lab.memory.db.execute('SELECT COUNT(*) FROM messages').fetchone()[0],1)
                lite.story_was_last=False
                self.assertIsNone(lite.recent_exchange())
            finally:lab.story.close();lab.memory.close()

    def test_structured_director_stream_is_assembled_before_parsing(self):
        parts=['{"value":','"synthetic"}']
        seen=[]
        def request(_endpoint,payload,timeout):
            seen.append(payload)
            lines=[json.dumps({'message':{'content':part},'done':False}) for part in parts]
            lines.append(json.dumps({'message':{'content':''},'done':True}))
            return io.BytesIO(('\n'.join(lines)+'\n').encode())
        with tempfile.TemporaryDirectory() as folder:
            director=StoryDirector(Path(folder)/'story.sqlite3',request,lambda:'synthetic',
                                   context_size=8192,stream_generation=True)
            try:
                result=director._generate('Synthetic instructions','Synthetic request',
                                          {'type':'object','properties':{'value':{'type':'string'}}},64)
                self.assertEqual(result,{'value':'synthetic'})
                self.assertTrue(seen[0]['stream'])
                self.assertEqual(seen[0]['options']['num_ctx'],8192)
            finally:director.close()

    def test_legacy_director_can_be_restored_without_replacing_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            data=Path(folder)
            (data/'GIZMO_Awakening_V2_EN.txt').write_text('Synthetic profile.',encoding='utf-8')
            config={'model':'synthetic','lean_core_enabled':True,'story_lite_enabled':True,
                    'story_enabled':True,'num_ctx':8192,'num_predict':160}
            lab=Lab(data=data,config=config)
            try:
                self.assertIsNone(lab.story)
                lab.ollama_ready=True;lab.configure_story()
                self.assertIsNotNone(lab.story_lite)
                old_path=lab.story.path
                lab.config['lean_core_enabled']=False
                lab.configure_story()
                self.assertIsNone(lab.story_lite)
                self.assertEqual(lab.story.path,old_path)
                self.assertFalse(lab.story.stream_generation)
            finally:
                if lab.story_lite:lab.story_lite.stop()
                if lab.story:lab.story.close()
                lab.memory.close()


if __name__=='__main__':unittest.main()
