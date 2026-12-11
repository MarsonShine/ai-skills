"""Use the repository's paired runner and blind grader with this audit's inputs."""

from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'six-skill-comparison'))
import compare
import run


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in ('run', 'blind', 'summary'):
        raise SystemExit('Choose run, blind or summary.')
    if sys.argv[1] == 'run':
        del sys.argv[1]
        run.HERE = HERE
        run.BASELINE = 'a473bb8bd2c66e7892ba075459cb0bfc44e79df7'
        run.FILES = ['cases-business.json', 'cases-code.json', 'cases-slices.json', 'cases-prose.json']
        run.SKILLS = ['business-solution-architect', 'find-code-simplifications',
                      'reviewable-change-slices', 'write-natural-prose']
        run.main()
    else:
        compare.ROOT = HERE
        compare.main()
