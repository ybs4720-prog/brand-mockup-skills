# -*- coding: utf-8 -*-
"""_포즈기록.md 겹침 검사 (03-cut-ref-board 검수 기준 P2·P3·P4·P5).

사용:
  python check_pose_log.py <_포즈기록.md> [--section 2회차] [--section 최종 ...]

--section: 제목(##)에 이 글자가 들어간 구역의 표 행만 본다 (반려된 옛 회차 제외용).
           안 주면 파일 전체.
검사 (WARN만 냄 — 최종 판단은 사람 눈):
  - 같은 레퍼런스 브랜드 2번+  (괄호 안 첫 단어, 예: "(BrandA 02)" → BrandA)
  - 얼굴·턱·모자 챙 손 2컷+
  - 전신 점프·킥·차올리기·무릎 높이 들기
  - 앉은 포즈
  - 같은 팔 배치(한 팔 위/한 팔 아래 등) 문구가 똑같은 행 2개+
"""
import sys, re, argparse
from collections import defaultdict

FACE = re.compile(r'모자 ?챙|턱|얼굴|입가|경례')
ACTION = re.compile(r'점프|킥|차올|무릎 ?높이|발 ?차|접어 ?들')
SIT = re.compile(r'앉')


def rows(path, sections):
    cur = ''
    for line in open(path, encoding='utf-8'):
        s = line.strip()
        if s.startswith('#'):
            cur = s
            continue
        if not s.startswith('|') or set(s) <= set('|-: '):
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if cells and cells[0] in ('컷',):
            continue
        if sections and not any(k in cur for k in sections):
            continue
        yield cur, cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('--section', action='append', default=[])
    o = ap.parse_args()
    brands = defaultdict(list)
    face, warn = [], []
    arm = defaultdict(list)
    n = 0
    for sec, c in rows(o.path, o.section):
        n += 1
        name = c[0]
        text = ' '.join(c[1:])
        for m in re.findall(r'\(([^)]+)\)', text):
            b = re.split(r'[\s_]+', m.strip())[0]
            if b and not b.isdigit():
                brands[b].append(name)
        hand = c[2] if len(c) > 2 else ''
        body = c[3] if len(c) > 3 else ''
        if FACE.search(hand):
            face.append(name)
        if ('전신' in name or '전신' in text) and ACTION.search(body + hand):
            warn.append(f'{name}: 전신 점프/킥/차올리기 계열 "{body}" → 차분한 서기 우선')
        if SIT.search(body):
            warn.append(f'{name}: 앉은 포즈 "{body}" → 지양')
        if hand:
            arm[hand].append(name)
    for b, cuts in brands.items():
        if len(cuts) > 1:
            warn.append(f'브랜드 {b} {len(cuts)}회: {", ".join(cuts)} → 세트당 1포즈')
    if len(face) > 1:
        warn.append(f'얼굴·턱·모자 손 {len(face)}컷: {", ".join(face)} → 세트당 최대 1컷')
    for h, cuts in arm.items():
        if len(cuts) > 1:
            warn.append(f'같은 손 배치 "{h}" {len(cuts)}회: {", ".join(cuts)}')
    print(f'== 행 {n}개 검사 (구역: {o.section or "전체"})')
    for w in warn:
        print('WARN', w)
    print(f'== WARN {len(warn)}')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
