import unittest,sqlite3
from unittest.mock import patch
import bot

class Test(unittest.TestCase):
    def setUp(self):
        bot.history.clear()
        self.db=sqlite3.connect(':memory:')
        bot.setup(self.db)
        self.addCleanup(self.db.close)
        send=patch('bot.tg')
        self.send=send.start()
        self.addCleanup(send.stop)
        ask=patch('bot.ask',return_value='Ответ')
        self.ask=ask.start()
        self.addCleanup(ask.stop)
    def runmsg(self,text,uid=1,kind='private',now=0):
        bot.handle(self.db,{'text':text,'chat':{'id':uid,'type':kind}},{1,2},now)
    def test_consent(self):
        self.runmsg('секрет',3)
        self.runmsg('секрет',kind='group')
        self.send.assert_not_called()
        self.runmsg('/ai')
        self.ask.assert_not_called()
        self.assertIn('/agree',self.send.call_args.kwargs['text'])
    def test_reminders(self):
        self.runmsg('/agree')
        self.runmsg('/track')
        self.runmsg('/track')
        self.send.reset_mock()
        for day in (7,30,90):
            bot.tick(self.db,{1},day*86400-1)
            self.send.assert_not_called()
            bot.tick(self.db,{1},day*86400)
            bot.tick(self.db,{1},day*86400)
            self.send.assert_called_once()
            self.assertIn(f'день {day}.',self.send.call_args.kwargs['text'])
            self.send.reset_mock()
        self.assertFalse(bot.history)
    def test_stop(self):
        self.runmsg('/agree')
        self.runmsg('/track')
        self.runmsg('/cancel')
        self.send.reset_mock()
        bot.tick(self.db,{1},100*86400)
        self.send.assert_not_called()
    def test_memory(self):
        for uid in (1,2):
            self.runmsg('/agree',uid)
            self.runmsg('выбор '+str(uid),uid)
        self.assertNotIn('выбор 1',str(self.ask.call_args))
        self.runmsg('/reset')
        self.assertEqual(set(bot.history),{2})
        self.assertNotIn('выбор',str(list(self.db.iterdump())))
    def test_signature(self):
        out=bot.render('<i> & '+'ю'*6000)
        self.assertLess(len(out),4096)
        self.assertIn('&lt;i&gt;',out)
        self.assertEqual(out.count('href='),2)
        self.assertIn('Кирилл Безиков',out)
    @patch.dict('os.environ',{'DAILY_LIMIT':'1'})
    def test_limit(self):
        self.runmsg('/agree')
        self.runmsg('a')
        self.runmsg('b')
        self.ask.assert_called_once()
    def test_source(self):
        selection=bot.fragments([{'role':'user','content':'золотые действия критерии'}])
        self.assertEqual(selection.count('Дополнение '),10)
        self.assertIn('Михаил Дашкиев.txt',selection)
        self.assertIn('золот',selection.lower())
    def test_model(self):
        with patch('bot.post',return_value={'status':'completed','output':[{'content':[{'type':'output_text','text':'Пример'}]}]}) as f, patch.dict('os.environ',{'OPENAI_API_KEY':'test','OPENAI_MODEL':'test'}):
            self.assertEqual(real_ask([]),'Пример')
            self.assertFalse(f.call_args.args[1]['store'])
real_ask=bot.ask
if __name__=='__main__':
    unittest.main()
