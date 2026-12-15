"""Install a local copy of the skill. No network. No overwriting."""
from pathlib import Path
import argparse, shutil, sys, tempfile

HERE=Path(__file__).resolve().parent
SOURCE=HERE/'skills'/'board'

def same(a,b):
    def contents(root):
        return {f.relative_to(root): f.read_bytes() for f in root.rglob('*') if f.is_file()}
    return contents(a)==contents(b)

def install(base,mode):
    if not (SOURCE/'SKILL.md').is_file() or len(list((SOURCE/'references').glob('*.*')))!=10:
        raise SystemExit('Нет полной базы. Распакуйте комплект целиком.')
    roots=['.agents','.claude'] if mode=='all' else ['.claude' if mode=='claude' else '.agents']
    targets=[base/x/'skills'/'board' for x in roots]
    for dest in targets:
        if dest.is_symlink() or (dest.exists() and not same(SOURCE,dest)):
            raise SystemExit('Уже есть другая версия. Сохраните её вне папки skills и повторите установку. '+str(dest))
    for dest in targets:
        if not dest.exists():
            dest.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                stage=Path(tmp)/'board'
                shutil.copytree(SOURCE,stage)
                if not same(SOURCE,stage):
                    raise SystemExit('Копия неполная. Установка остановлена.')
                if dest.exists():
                    raise SystemExit('Папка уже занята.')
                stage.rename(dest)
        print('Готово',dest)
    print('Начните новый диалог. Claude Code и Antigravity — /board, Codex — $board.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['all','claude','codex','antigravity','shared'],nargs='?',default='all')
    parser.add_argument('--project',type=Path)
    args=parser.parse_args()
    target=args.project.expanduser().resolve() if args.project else Path.home()
    if not target.is_dir():
        sys.exit('Укажите существующий каталог проекта.')
    print((HERE/'LICENSE.md').read_text(encoding='utf-8'))
    print('Установка в',target,'Вариант',args.mode)
    if input('Для принятия условий и установки введите 1 и нажмите Enter: ').strip()!='1':
        sys.exit('Отменено.')
    install(target,args.mode)
