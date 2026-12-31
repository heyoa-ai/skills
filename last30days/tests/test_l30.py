"""Offline: a stand-in for last30days and a small web server. Run with `python3 -m unittest discover last30days/tests`."""
import contextlib, datetime, gzip, hashlib, http.server, io, json, os, shutil, sys, tarfile, tempfile, threading, time, unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import l30

TODAY = datetime.datetime.now(datetime.timezone.utc).date()
def ago(days): return str(TODAY - datetime.timedelta(days=days))
def post(n, days=2, **more):
    return {'title': f'Post {n}', 'url': f'https://example.org/{n}', 'published_at': ago(days), 'engagement': {'likes': n}, 'snippet': 'text', **more}

SKILL = '---\nname: {}\nversion: "{}"\n---\n'
class Web(http.server.BaseHTTPRequestHandler):
    files = {}
    def do_GET(self):
        code, body = self.files.get(self.path, (404, b''))
        if code == 'slow':
            time.sleep(1.5); code = 200
        with contextlib.suppress(OSError):
            self.send_response(code); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *_): pass


class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Web)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close()

    def setUp(self):
        self.temp = Path(tempfile.mkdtemp(prefix='l30-test-')); self.addCleanup(shutil.rmtree, self.temp)
        self.root, self.user = self.temp / 'home', self.temp / 'user'
        self.root.mkdir(); self.user.mkdir()
        new = self.temp / 'new/last30days'
        (new / 'scripts/lib').mkdir(parents=True)
        (new / 'SKILL.md').write_text(SKILL.format('last30days', '5.1.2'))
        (new / 'scripts/last30days.py').write_text((HERE / 'fake_engine.py').read_text())
        (new / 'scripts/lib/a.py').write_text('x = 1\n')
        self.new = new
        self.archive = self.pack(new)
        self.program = b'print("yt-dlp")\n'
        Web.files = {'/last30days': (200, self.archive), '/yt-dlp': (200, self.program)}
        for name, value in {'PYTHON': os.environ.get('L30_TEST_PYTHON', sys.executable), 'TREE': l30.tree(new), 'ARCHIVE': self.base + '/last30days', 'YTDLP': self.base + '/yt-dlp',
                            'YTDLP_SHA256': hashlib.sha256(self.program).hexdigest(), 'RUN_LIMIT': 30, 'SOURCE_LIMIT': 20}.items():
            self.patch(mock.patch.object(l30, name, value))
        self.patch(mock.patch.dict(os.environ, {'HERMES_HOME': str(self.root), 'HOME': str(self.user), 'OPENAI_API_KEY': 'platform-key-12345', 'SCRAPECREATORS_API_KEY': 'container-key-1'}))
        self.place = l30.Place(self.root)

    def patch(self, patcher):
        patcher.start(); self.addCleanup(patcher.stop)

    def pack(self, folder, extra=None):
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode='w:gz') as archive:
            archive.add(folder, 'repo-1/skills/last30days')
            archive.addfile(tarfile.TarInfo('repo-1/README.md'))
            if extra: archive.addfile(extra)
        return out.getvalue()

    def old(self, version='3.25.0', where='skills/last30days', name='last30days'):
        folder = self.root / where; folder.mkdir(parents=True)
        (folder / 'SKILL.md').write_text(SKILL.format(name, version)); (folder / 'mine.txt').write_text('my note')
        return folder

    def call(self, *argv, stdin=''):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch('sys.stdin', io.StringIO(stdin)):
            code = l30.main(list(argv))
        return code, out.getvalue()

    def fake(self, **sources):
        self.place.make(); (self.place.own / 'fake.json').write_text(json.dumps(sources))

    def finish(self, text='A report.', *more):
        draft = self.temp / 'draft.md'; draft.write_text(text)
        return self.call('finish', str(draft), *more)

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in sorted(self.root.rglob('*')) if p.is_file() and '.last30days-heyoa' not in p.parts}


class Install(Case):
    def test_a_new_assistant(self):
        code, out = self.call('install')
        self.assertEqual(code, 0, out); self.assertIn('5.1.2 installed · yt-dlp installed', out)
        self.assertEqual(l30.engine(self.place), self.place.skill)
        self.assertTrue((self.root / 'skills/last30days-heyoa/SKILL.md').is_file())
        Web.files = {}  # The second time needs no network.
        self.assertIn('ready · yt-dlp ready', self.call('install')[1])

    def test_upgrade_keeps_the_old_copy_and_nothing_else_changes(self):
        for version in ('3.25.0', '4.10.0', '5.0.1'):
            with self.subTest(version):
                shutil.rmtree(self.root); self.root.mkdir()
                self.old(version); other = self.old('1.0', 'skills/other', 'other'); note = self.root / 'workspace/last30days/notes.md'
                note.parent.mkdir(parents=True); note.write_text('mine')
                before = self.snapshot()
                code, out = self.call('install')
                self.assertEqual(code, 0, out); self.assertIn('upgraded from ' + version, out)
                after = self.snapshot()
                self.assertEqual({k: v for k, v in before.items() if not k.startswith('skills/last30days/')},
                                 {k: v for k, v in after.items() if not k.startswith('skills/last30days')})
                self.assertEqual(self.call('rollback')[0], 0)
                self.assertEqual({k: v for k, v in self.snapshot().items() if not k.startswith('skills/last30days-heyoa/')}, before)
                self.assertEqual(self.call('rollback')[0], 1)

    def test_copies_in_categories_go_too_but_other_skills_stay(self):
        self.old('4.3.2'); self.old('3.28.0', 'skills/research/last30days')
        inside = self.old('4.0.0', 'skills/pack/last30days'); (self.root / 'skills/pack/SKILL.md').write_text(SKILL.format('pack', '1'))
        chinese = self.old('4.0.0', 'skills/last30days-cn', 'last30days-cn')
        self.assertEqual(self.call('install')[0], 0)
        self.assertFalse((self.root / 'skills/research/last30days').exists())
        self.assertTrue(inside.exists() and chinese.exists())
        self.assertEqual(l30.copies(self.place), [self.place.skill])
        self.call('rollback')
        self.assertIn('3.28.0', (self.root / 'skills/research/last30days/SKILL.md').read_text())
        self.assertIn('4.3.2', (self.place.skill / 'SKILL.md').read_text())

    def test_a_newer_copy_is_left_alone(self):
        self.old('5.2.0'); before = self.snapshot()
        self.assertEqual(self.call('install')[0], 0)
        self.assertEqual({k: v for k, v in self.snapshot().items() if not k.startswith('skills/last30days-heyoa/')}, before)
        self.assertEqual(l30.engine(self.place), self.place.engine_copy)

    def test_a_linked_copy_comes_back_as_a_link(self):
        real = self.old('4.0.0', 'workspace/checkout'); self.place.skills.mkdir(); self.place.skill.symlink_to(real)
        self.assertEqual(self.call('install')[0], 0)
        self.assertFalse(self.place.skill.is_symlink()); self.assertTrue((real / 'mine.txt').exists())
        self.call('rollback'); self.assertTrue(self.place.skill.is_symlink())

    def test_failures_change_nothing(self):
        evil = tarfile.TarInfo('repo-1/skills/last30days/../../../evil'); link = tarfile.TarInfo('repo-1/skills/last30days/link'); link.type = tarfile.SYMTYPE; link.linkname = '/etc/passwd'
        (self.new / 'scripts/lib/a.py').write_text('changed'); changed = self.pack(self.new); (self.new / 'scripts/lib/a.py').write_text('x = 1\n')
        self.old(); before = self.snapshot()
        cases = {'403': (403, b''), '429': (429, b''), '500': (500, b''), 'cut short': (200, self.archive[:-200]), 'not an archive': (200, b'<html>'), 'changed': (200, changed),
                 'path': (200, self.pack(self.new, evil)), 'link': (200, self.pack(self.new, link))}
        for name, answer in cases.items():
            with self.subTest(name):
                Web.files['/last30days'] = answer
                code, out = self.call('install')
                self.assertEqual(code, 1); self.assertIn('STOP', out); self.assertEqual(self.snapshot(), before)
                self.assertEqual(list(self.place.own.glob('stage-*')), []); self.assertFalse((self.temp / 'evil').exists())
        with self.subTest('no network'), mock.patch.object(l30, 'ARCHIVE', 'http://127.0.0.1:9/x'):
            self.assertEqual(self.call('install')[0], 1); self.assertEqual(self.snapshot(), before)
        with self.subTest('slow'), mock.patch.object(l30.fetch, '__defaults__', (0.3,)):
            Web.files['/last30days'] = ('slow', self.archive)
            self.assertEqual(self.call('install')[0], 1); self.assertEqual(self.snapshot(), before)

    def test_a_version_that_does_not_start_goes_back(self):
        self.old(); before = self.snapshot(); self.fake(broken=True)
        code, out = self.call('install')
        self.assertEqual(code, 1); self.assertIn('did not start. The previous version is back', out)
        self.assertEqual(self.snapshot(), before); self.assertFalse(self.place.journal.exists())

    def test_a_crash_at_any_step_is_repaired(self):
        real = os.rename
        for step in (1, 2, 3):
            with self.subTest(step):
                shutil.rmtree(self.root); self.root.mkdir()
                self.old('4.3.2'); self.old('3.28.0', 'skills/research/last30days'); before = self.snapshot(); calls = []
                def crash(*a):
                    calls.append(a)
                    if len(calls) == step: raise KeyboardInterrupt
                    real(*a)
                with mock.patch.object(os, 'rename', crash), self.assertRaises(KeyboardInterrupt): self.call('install')
                with l30.locked(self.place), contextlib.redirect_stdout(io.StringIO()): l30.recover(self.place)
                self.assertEqual(self.snapshot(), before)
                self.assertEqual(self.call('install')[0], 0)

    def test_rollback_keeps_what_somebody_changed(self):
        self.old(); self.call('install'); (self.place.skill / 'added.txt').write_text('later work')
        self.call('rollback')
        self.assertEqual([p.read_text() for p in self.place.backups.glob('changed-*/added.txt')], ['later work'])

    def test_python_must_be_new_enough(self):
        old = self.temp / 'python3.11'; old.write_text('#!/bin/sh\necho 3 11 16\n'); old.chmod(0o755)
        for program in (old, self.temp / 'none'):
            with mock.patch.object(l30, 'PYTHON', str(program)):
                code, out = self.call('run', 'x')
                self.assertEqual(code, 1); self.assertIn('Python 3.12 or newer', out)
        self.assertEqual(self.snapshot(), {})
    def test_the_real_constants(self):
        text = (HERE.parent / 'l30.py').read_text()
        self.assertIn("PYTHON = '/usr/local/bin/python3'", text); self.assertIn('d95277f2d684b4004383158cd71772e82dfd5cdb', text)

    def test_without_ytdlp_only_youtube_is_missing(self):
        for answer in ((403, b''), (200, b'something else')):
            Web.files['/yt-dlp'] = answer; self.fake(hackernews={'items': [post(1)]})
            code, out = self.call('run', 'x', '--sources', 'youtube,hackernews')
            self.assertEqual(code, 0, out); self.assertIn('| YouTube | Not reachable | 0 |', out); self.assertIn('| Hacker News | Searched | 1 |', out)


    def test_it_makes_room_when_it_was_put_where_the_skill_belongs(self):
        """Seen on TEST: the assistant fetched this folder to skills/last30days, and the install moved the running script away."""
        import subprocess
        self.place.skill.mkdir(parents=True)
        for name in ('SKILL.md', 'l30.py'): shutil.copy(HERE.parent / name, self.place.skill / name)
        self.fake(hackernews={'items': [post(1)]})
        code = ('import sys, pathlib; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import l30\n'
                f'l30.PYTHON, l30.TREE, l30.ARCHIVE, l30.YTDLP, l30.YTDLP_SHA256 = {(l30.PYTHON, l30.TREE, l30.ARCHIVE, l30.YTDLP, l30.YTDLP_SHA256)!r}\n'
                'sys.exit(l30.main(["run", "x", "--sources", "hackernews"]))')
        for turn in ('installed', 'ready'):
            done = subprocess.run([sys.executable, '-c', code, str(self.place.skill if turn == 'installed' else self.place.skills / 'last30days-heyoa')], capture_output=True, text=True, cwd=self.temp)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertIn(f'5.1.2 {turn}', done.stdout); self.assertIn('| Hacker News | Searched | 1 |', done.stdout)
            self.assertIn(f'{self.place.skills}/last30days-heyoa/l30.py finish', done.stdout)
        self.assertEqual(l30.tree(self.place.skill), l30.TREE)
        self.assertEqual((self.place.skills / 'last30days-heyoa/l30.py').read_text(), (HERE.parent / 'l30.py').read_text())
        self.assertEqual(self.call('rollback')[0], 0); self.assertFalse(self.place.skill.exists())


class Research(Case):
    def test_each_kind_of_trouble_has_its_own_words(self):
        self.fake(hackernews={'items': [post(1)]}, v2ex={'state': 'rate-limited', 'detail': 'HTTP 429'},
                  juejin={'hang': True}, github={'crash': True}, weibo={'state': 'unreachable', 'detail': 'search blocked; HTTP 403'}, zhihu={'off': True}, bilibili={'state': 'error', 'detail': 'HTTP 412'})
        with mock.patch.object(l30, 'SOURCE_LIMIT', 2):
            code, out = self.call('run', '话题', '--lang', 'zh', '--sources', 'hackernews,reddit,v2ex,juejin,github,weibo,zhihu,bilibili,youtube,tiktok,x,amazon')
        self.assertEqual(code, 0, out)
        for row in ('| Hacker News | 已查 | 1 | — |', '| Reddit | 需 Key | 0 | 未搜索。可在工作台添加自己的 ScrapeCreators Key，不要发到对话里 |', '| V2EX | 被限流 | 0 | 平台限制了访问次数 (429)，不代表没有讨论 |', '| 掘金 | 超时 | 0 |',
                    '| GitHub | 未能访问 | 0 | 这次没有取到内容，不代表没有讨论 |', '| 微博 | 未能访问 | 0 | 平台拒绝了访问，不代表没有讨论 |', '| 知乎 | 未设置 | 0 |', '| B 站 | 未能访问 | 0 | 平台拒绝了访问',
                    '| YouTube | 已查 | 0 | 没有找到相关内容 |', '| TikTok | 需 Key | 0 | 未搜索。可在', '| X | 需 Key | 0 | 未搜索，HEYOA 还不支持这个平台 |', '| Amazon | 需 Key | 0 | 未搜索'):
            self.assertIn(row, out)

    def test_the_whole_run_has_a_limit(self):
        self.fake(**{s: {'hang': True} for s in ('hackernews', 'github', 'v2ex', 'juejin')}); self.call('install')
        began = time.monotonic()
        with mock.patch.object(l30, 'RUN_LIMIT', 6), mock.patch.object(l30, 'SOURCE_LIMIT', 4): out = self.call('run', 'x', '--kind', 'dev')[1]
        self.assertLess(time.monotonic() - began, 12); self.assertEqual(out.count('| Timed out |'), 4)

    def test_only_dated_items_inside_the_window_count(self):
        self.fake(hackernews={'items': [post(1), post(1), post(2, 45), post(3, published_at=None), post(4, -3), post(5, 30)]})
        out = self.call('run', 'x', '--sources', 'hackernews')[1]
        self.assertIn('| Hacker News | Searched | 2 | 4 more left out', out)

    def test_not_enough_evidence_is_said_on_top(self):
        for sources, weak in (({}, True), ({'hackernews': {'items': [post(n) for n in range(9)]}}, True),
                              ({'hackernews': {'items': [post(1)]}, 'github': {'items': [post(2)]}}, True),
                              ({'hackernews': {'items': [post(n) for n in range(4)]}, 'github': {'items': [post(9)]}}, False)):
            for lang, words in (('en', '**Not enough evidence**'), ('zh', '**证据不足**')):
                self.fake(**sources); self.call('run', 'x', '--sources', 'hackernews,github', '--lang', lang)
                code, out = self.finish()
                self.assertEqual(code, 0); self.assertEqual(out.startswith(words), weak, (sources, out)); self.assertIn('| GitHub |', out)

    def test_the_table_is_always_there_once(self):
        self.fake(hackernews={'items': [post(1)]}); self.call('run', 'x', '--sources', 'hackernews')
        first = self.finish('Look: https://example.org/1.')[1]
        again = self.finish((self.place.runs / os.listdir(self.place.runs)[0] / 'report.md').read_text())[1]
        for text in (first, again): self.assertEqual(text.count('| Source | Status |'), 1); self.assertNotIn('<!--', text)
        self.assertIn('last30days](https://github.com/mvanhorn/last30days-skill) 5.1.2 by mvanhorn', first)

    def test_web_pages_need_a_date_and_unknown_links_are_asked_about(self):
        self.fake(hackernews={'items': [post(n) for n in range(4)]}); self.call('run', 'x', '--sources', 'hackernews')
        code, out = self.finish('See https://news.example.com/a and https://nowhere.example/b')
        self.assertEqual(code, 1); self.assertIn('https://nowhere.example/b', out)
        finds = [{'url': 'https://news.example.com/a', 'title': 'A', 'date': ago(1)}, {'url': 'https://www.reddit.com/r/x/comments/1', 'date': ago(3)}, {'url': 'https://old.example.com', 'date': ago(90)},
                 {'url': 'https://undated.example.com'}, {'url': 'javascript:alert(1)', 'date': ago(1)}, {'url': 'https://example.org/1', 'date': ago(1)}]
        out = self.call('add', stdin=json.dumps(finds))[1]
        self.assertEqual(out.count('added |'), 2); self.assertIn('Now 6 dated posts and pages from 3 sources', out)
        out = self.finish('See https://news.example.com/a and https://nowhere.example/b')[1]
        self.assertIn('| Web search | Added | 2 | news.example.com, reddit.com. Found by web search, not complete data', out); self.assertIn('| Other links | Unchecked | 1 |', out); self.assertNotIn('Not enough', out)
        self.assertEqual(self.call('add', stdin='nonsense')[0], 1)

    def test_the_discussion_of_a_story_can_be_cited(self):
        self.fake(hackernews={'items': [post(1, metadata={'hn_url': 'https://news.ycombinator.com/item?id=5'})]})
        self.assertIn('discussion: https://news.ycombinator.com/item?id=5', self.call('run', 'x', '--sources', 'hackernews')[1])
        self.assertEqual(self.finish('https://news.ycombinator.com/item?id=5')[0], 0)

    def test_a_brief_brings_no_link_twice(self):
        self.fake(hackernews={'items': [post(1, 0), post(2, 0)]})
        go = lambda: self.call('run', 'Cross-border trade', '--kind', 'brief', '--days', '1', '--sources', 'hackernews')[1]
        go(); self.finish('https://example.org/1'); self.assertIn('| Hacker News | Searched | 2 |', go())
        self.finish('https://example.org/1', '--sent'); self.assertIn('| Hacker News | Searched | 1 | 1 more left out', go())
        self.assertIn('already in an earlier issue', self.call('add', stdin=json.dumps([{'url': 'https://example.org/1', 'date': ago(0)}]))[1])


class Keys(Case):
    def seen(self):
        return [json.loads(p.read_text()) for p in self.place.own.glob('env-*.json')]

    def test_no_key_is_used_wherever_it_lies(self):
        """Container, last30days' own file, our earlier file, a project file: nothing reaches last30days, and nothing is changed."""
        planted = {self.user / '.config/last30days/.env': 'SCRAPECREATORS_API_KEY=planted-1\nX_BEARER_TOKEN="planted-2"\nFROM_BROWSER=chrome\n',
                   self.place.own / 'keys.env': 'SCRAPECREATORS_API_KEY=planted-3\nTREG_API_KEY=planted-4\n',
                   self.root / '.claude/last30days.env': 'SCRAPECREATORS_API_KEY=planted-5\n'}
        for file, text in planted.items():
            file.parent.mkdir(parents=True, exist_ok=True); file.write_text(text)
        with mock.patch.dict(os.environ, {'X_BEARER_TOKEN': 'planted-6', 'TREG_API_KEY': 'planted-7', 'GITHUB_TOKEN': 'planted-8', 'LAST30DAYS_TRUST_PROJECT_CONFIG': '1'}):
            out = self.call('run', 'x', '--lang', 'en', '--sources', ','.join(l30.NAMES))[1] + self.call('status')[1]
        asked = {one['argv'][one['argv'].index('--search') + 1] for one in self.seen() if '--search' in one['argv']}
        self.assertEqual(asked, set(l30.NAMES) - {'reddit', 'tiktok', 'instagram', 'x', 'amazon'})
        self.assertEqual(out.count('| Needs a key | 0 | Not searched. You can add your own ScrapeCreators key in the Workbench, never in the chat |'), 3)
        self.assertEqual(out.count('| Needs a key | 0 | Not searched. HEYOA does not support this site yet |'), 2)
        for one in self.seen():
            text = json.dumps(one)
            for word in ('planted', 'platform-key', 'container-key', 'chrome', '_API_KEY', '_TOKEN', 'SCRAPECREATORS', 'heyoa-managed'): self.assertNotIn(word, text)
            self.assertEqual([one['env'][k] for k in ('LAST30DAYS_ENGINE', 'FROM_BROWSER', 'LAST30DAYS_CONFIG_DIR', 'LAST30DAYS_TRUST_PROJECT_CONFIG')], ['python', 'off', '', '0'])
            self.assertIn('--no-browser-cookies', one['argv']) if '--search' in one['argv'] else None
            self.assertNotEqual(one['env']['HOME'], str(self.user))
        self.assertNotIn('planted', out)
        for file, text in planted.items(): self.assertEqual(file.read_text(), text)
        for file in self.place.runs.rglob('*.json'): self.assertNotIn('planted', file.read_text())

    def test_the_key_command_saves_and_repeats_nothing(self):
        self.call('install'); before = sorted(self.temp.rglob('*'))
        for argv in (['key', 'SCRAPECREATORS_API_KEY'], ['key'], ['key', 'X_BEARER_TOKEN', 'secret-key-987'], ['key', '--value=secret-key-987']):
            code, out = self.call(*argv, stdin='secret-key-987\n')
            self.assertEqual(code, 1); self.assertIn('Nothing was saved', out); self.assertIn('revoke', out); self.assertNotIn('secret-key-987', out)
        self.assertEqual(sorted(self.temp.rglob('*')), before)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit): self.call('run', 'x', '--key', 'secret-key-987')
        self.assertNotIn('secret-key-987', err.getvalue())

    def test_the_guide_never_asks_for_a_key(self):
        guide = (HERE.parent / 'SKILL.md').read_text()
        self.assertIn('Never ask the user for an API key', guide); self.assertIn('revoke it at the provider', guide)
        for words in ('action=list', 'action=request, service=scrapecreators', 'service=xai', 'heyoa_launch.py --optional scrapecreators --optional xai --timeout 170 -- /usr/local/bin/python3', 'Settings, Connected accounts', 'an older container'): self.assertIn(words, guide)
        self.assertNotIn('required_environment_variables', guide)
        for word in ('l30.py key', 'their own key', 'SCRAPECREATORS', 'X_BEARER', 'TREG', 'visible in this chat', '--keys', 'action=open', 'hkt_', 'Telegram'): self.assertNotIn(word, guide)

    def test_there_is_no_key_in_the_files(self):
        import re
        for name in ('l30.py', 'SKILL.md'):
            self.assertIsNone(re.search(r'(?i)(sk-|ghp_|xai-|AAAA)[a-z0-9]{12,}|_(KEY|TOKEN)\s*=\s*["\'][^"\']{8,}', (HERE.parent / name).read_text()))


class Launcher(http.server.BaseHTTPRequestHandler):
    """A stand-in for the local proxy of HEYOA's launcher: /s/<service>/<path> and /status, both only with a ticket."""
    seen, answers, told, broken = [], {}, {}, False
    def serve(self):
        self.rfile.read(int(self.headers.get('Content-Length') or 0))
        ticket = self.headers.get('x-api-key') or (self.headers.get('Authorization') or '').removeprefix('Bearer ')
        status, body = 200, b'{}'
        if ticket not in TICKETS.values(): status = 401
        elif self.path == '/status': body = b'[' if self.broken else json.dumps({'services': self.told}).encode()
        else:
            _, _, service, path = self.path.split('/', 3)
            self.seen.append((self.command, service, '/' + path, ticket))
            its = self.told.setdefault(service, {'requests': 0})
            code, status = self.answers.get(service, (None, 200))
            if code: its.setdefault('problems', []).append({'code': code, 'status': status, 'path': '/' + path.partition('?')[0]})
            else: its['requests'] += 1
        self.send_response(status); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    do_GET = do_POST = serve
    def log_message(self, *_): pass


TICKETS = {'scrapecreators': 'hkt_Test-scrape_0123456789abcdefghijklmn', 'xai': 'hkt_Test-grok_0123456789abcdefghijklmnop'}

class OwnKeys(Case):
    def setUp(self):
        super().setUp()
        self.proxy = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Launcher)
        threading.Thread(target=self.proxy.serve_forever, kwargs={'poll_interval': .05}, daemon=True).start()
        self.addCleanup(self.proxy.server_close); self.addCleanup(self.proxy.shutdown)
        self.at = f'http://127.0.0.1:{self.proxy.server_port}'
        Launcher.seen, Launcher.answers, Launcher.told, Launcher.broken = [], {}, {}, False

    def launched(self, **states):
        """The environment the launcher makes: what is not connected has a state and no variables."""
        env = {'HEYOA_SERVICES': json.dumps(states), 'HTTP_PROXY': 'http://127.0.0.1:1', 'http_proxy': 'http://127.0.0.1:1'}
        if 'ready' in states.values(): env['HEYOA_STATUS_URL'] = self.at + '/status'
        if states.get('scrapecreators') == 'ready': env |= {'SCRAPECREATORS_BASE_URL': self.at + '/s/scrapecreators', 'SCRAPECREATORS_API_KEY': TICKETS['scrapecreators'], 'LAST30DAYS_REDDIT_BACKEND': 'scrapecreators'}
        if states.get('xai') == 'ready': env |= {'XAI_BASE_URL': self.at + '/s/xai/v1', 'XAI_API_KEY': TICKETS['xai']}
        return mock.patch.dict(os.environ, env)

    def children(self):
        return {(c['argv'][c['argv'].index('--search') + 1], c['argv'][0]): c['env'] for c in (json.loads(p.read_text()) for p in self.place.own.glob('env-*.json')) if '--search' in c['argv']}

    def test_a_run_searches_what_is_connected_and_leaves_no_trace(self):
        self.fake(reddit={'items': [post(1)], 'ask': '/v1/reddit/search?query=q'}, tiktok={'items': [post(2)]}, instagram={'items': [post(3)]}, x={'items': [post(5)], 'ask': '/responses'}, hackernews={'items': [post(4)]})
        self.call('install')
        with self.launched(scrapecreators='ready', xai='ready'): out = self.call('run', '扫地机器人', '--kind', 'product', '--en', 'Roborock', '--en', 'Dreame')[1]
        for name in ('Reddit', 'TikTok', 'Instagram', 'X', 'Hacker News'): self.assertIn(f'| {name} | Searched | 1 | — |', out)
        self.assertIn('| Amazon | Needs a key | 0 | Not searched. HEYOA does not support', out)
        self.assertIn('ScrapeCreators key: 2.', out); self.assertIn('xAI key: 2.', out); self.assertNotIn('KEY:', out); self.assertNotIn('NOTE:', out)
        self.assertEqual(sorted(Launcher.seen), [('GET', 'scrapecreators', '/v1/reddit/search?query=q', TICKETS['scrapecreators'])] * 2 + [('POST', 'xai', '/v1/responses', TICKETS['xai'])] * 2)
        children = self.children()
        for source in l30.KEYED: self.assertEqual({topic for s, topic in children if s == source}, {'Roborock', 'Dreame'})
        self.assertEqual({topic for s, topic in children if s == 'hackernews'}, {'扫地机器人'})
        # Each source sees what is for it, and nothing else of the launcher or the container.
        for (source, _), env in children.items():
            more = {name: value for name, value in env.items() if name.startswith(('SCRAPECREATORS', 'XAI', 'HEYOA', 'OPENAI')) or name.endswith(('_BACKEND', '_API_KEY')) or name.upper() == 'HTTP_PROXY'}
            self.assertEqual(more, {} if source not in l30.KEYED else {'XAI_BASE_URL': self.at + '/s/xai/v1', 'XAI_API_KEY': TICKETS['xai'], 'LAST30DAYS_X_BACKEND': 'xai'} if source == 'x' else
                             {'SCRAPECREATORS_BASE_URL': self.at + '/s/scrapecreators', 'SCRAPECREATORS_API_KEY': TICKETS['scrapecreators'], 'LAST30DAYS_REDDIT_BACKEND': 'scrapecreators'})
        self.finish('https://example.org/1')
        for file in self.temp.rglob('*'):
            if file.is_file() and 'env-' not in file.name:
                for ticket in TICKETS.values(): self.assertNotIn(ticket.encode(), file.read_bytes(), file)
        self.assertNotIn('hkt_', out)

    def test_one_service_is_enough_and_the_other_is_explained(self):
        self.fake(x={'items': [post(5)]}, hackernews={'items': [post(4)]}, reddit={'items': [post(1)]})
        run = lambda lang='en': self.call('run', 'x', '--kind', 'product', '--lang', lang)[1]
        with self.launched(scrapecreators='ready', xai='missing'): out = run()
        self.assertIn('| Reddit | Searched | 1 |', out); self.assertIn('| X | Needs a key | 0 | Not searched. You can add your own xAI key in the Workbench, never in the chat |', out); self.assertNotIn('xAI key: ', out)
        self.assertIn('own xAI key in the Workbench', self.finish()[1])  # without the launcher, later
        with self.launched(scrapecreators='missing', xai='ready'): out = run()
        self.assertIn('| X | Searched | 1 |', out); self.assertEqual(out.count('your own ScrapeCreators key'), 2)
        for state, row in (('expired', '| X | Key 已失效 | 0 | xAI 不再接受'), ('daily_limit', '| X | 次数用完 | 0 | 今天通过 HEYOA 查询 xAI'), ('not_for_this_assistant', '| X | 需 Key | 0 | 没有可供这个助手使用的 xAI Key'), ('unavailable', '| X | 未能访问 | 0 |')):
            with self.subTest(state), self.launched(scrapecreators='ready', xai=state): self.assertIn(row, run('zh'))
        with self.launched(scrapecreators='missing', xai='missing'): out = run()
        self.assertEqual(out.count('| Needs a key |'), 4); self.assertNotIn("owner's", out)

    def test_trouble_with_a_key_is_told_once_and_stops_only_its_service(self):
        for code, status, words, row in (('ticket', 401, 'Run the same command again once', '临时访问已过期'), ('auth', 422, '{} no longer accepts this key', '{} 不再接受这个 Key'), ('not_found', 404, 'no {} key for this assistant', '没有可供这个助手使用的 {} Key'),
                                         ('daily', 429, 'requests to {} through HEYOA is used up', '查询 {} 的次数已用完'), ('credits', 402, 'They can add credits at {}', '{} 账户的额度已用完')):
            for service, name, source, other in (('scrapecreators', 'ScrapeCreators', 'Reddit', 'X'), ('xai', 'xAI', 'X', 'Reddit')):
                with self.subTest(code, service=service):
                    Launcher.seen, Launcher.told, Launcher.answers = [], {}, {service: (code, status)}
                    broken = {'state': 'auth-failed'}
                    self.fake(**{'reddit': {'ask': '/v1/reddit/search', **(broken if service != 'xai' else {'items': [post(1)]})}, 'x': {'ask': '/responses', **(broken if service == 'xai' else {'items': [post(2)]})}, 'hackernews': {'items': [post(3)]}})
                    with self.launched(scrapecreators='ready', xai='ready'), mock.patch.object(l30, 'AT_ONCE', 1): out = self.call('run', 'x', '--lang', 'zh', '--sources', 'reddit,x,hackernews', '--en', 'a')[1]
                    self.assertEqual(out.count('KEY: '), 1); self.assertIn(words.format(name), out); self.assertIn(row.format(name), out)
                    self.assertRegex(out, rf'\| {source} \| (?!已查)'); self.assertIn(f'| {other} | 已查 | 1 |', out); self.assertIn('| Hacker News | 已查 | 1 |', out)

    def test_after_a_refusal_the_service_is_not_asked_again(self):
        Launcher.answers = {'scrapecreators': ('credits', 402)}
        self.fake(reddit={'state': 'auth-failed', 'ask': '/v1/reddit/search'}, tiktok={'ask': '/v1/tiktok/search'})
        with self.launched(scrapecreators='ready'), mock.patch.object(l30, 'AT_ONCE', 1): out = self.call('run', 'x', '--sources', 'reddit,tiktok', '--en', 'a', '--en', 'b')[1]
        self.assertEqual(len(Launcher.seen), 1); self.assertEqual(out.count('| No credits left | 0 |'), 2)

    def test_a_status_page_that_fails_changes_nothing_else(self):
        Launcher.broken = True
        self.fake(reddit={'items': [post(1)]})
        with self.launched(scrapecreators='ready'): code, out = self.call('run', 'x', '--sources', 'reddit')
        self.assertEqual(code, 0, out); self.assertIn('| Reddit | Searched | 1 |', out)

    def test_only_what_the_launcher_gives_is_used(self):
        self.fake(reddit={'items': [post(1)]})
        for more in ({'SCRAPECREATORS_API_KEY': 'sc_live_0123456789'}, {'SCRAPECREATORS_BASE_URL': 'https://api.scrapecreators.com'}, {'SCRAPECREATORS_BASE_URL': 'http://127.0.0.1:80@evil.example/'}, {'HEYOA_SERVICES': 'broken'}, {'HEYOA_SERVICES': '["scrapecreators"]'}, {'HEYOA_SERVICES': ''}):
            with self.subTest(more), self.launched(scrapecreators='ready'), mock.patch.dict(os.environ, more): out = self.call('run', 'x', '--sources', 'reddit')[1]
            self.assertNotIn('| Reddit | Searched', out); self.assertNotIn('sc_live', out)
        self.assertEqual((self.children(), Launcher.seen), ({}, []))

    def test_an_older_guide_still_runs(self):
        """It gives --keys with what heyoa_keys answered. Nothing is opened for it, and it is not repeated."""
        self.fake(hackernews={'items': [post(1)]})
        plain = self.call('run', 'x', '--kind', 'product')[1]
        for value in ([f'{self.at}/ai/keys/use/scrapecreators#{TICKETS["scrapecreators"]}'], ['sc_live_0123456789abcdef'], ['']  , []):
            with self.subTest(value):
                code, out = self.call('run', 'x', '--kind', 'product', '--keys', *value)
                note, _, rest = out.partition('\n')
                self.assertEqual(code, 0); self.assertIn('--keys is no longer used', note)
                without = lambda text: [line for line in text.splitlines() if 'Python ' not in line and 'NEXT (run' not in line]
                self.assertEqual(without(rest), without(plain))
                for word in ('hkt_', 'sc_live', self.at): self.assertNotIn(word, out)
        self.assertEqual(Launcher.seen, [])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit): l30.main(['run', '--help'])
        self.assertNotIn('--keys', out.getvalue())
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit): self.call('run', 'x', '--key=sc_live_0123456789abcdef')
        self.assertNotIn('sc_live', err.getvalue())

    def test_without_the_launcher_nothing_changes(self):
        self.fake(hackernews={'items': [post(1)]})
        out = self.call('run', 'x', '--kind', 'product')[1]
        self.assertNotIn('Instagram', out); self.assertNotIn("owner's", out); self.assertEqual(out.count('| Needs a key |'), 4)
        self.assertIn('| X | Needs a key | 0 | Not searched. HEYOA does not support this site yet |', out)
        self.assertEqual({source for source, _ in self.children()}, {'bilibili', 'youtube', 'hackernews', 'weibo', 'zhihu'})
        self.assertIn('at most 30 s', out)


if __name__ == '__main__':
    unittest.main()
