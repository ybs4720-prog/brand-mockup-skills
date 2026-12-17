# -*- coding: utf-8 -*-
"""상품 이미지 시안·합성본 기계 검사 (05-tone-check 검수 기준 T1·T2).

사용:
  python check_image.py <이미지 또는 폴더> [...] [--aspect 9:16|1:1|any] [--min-side 1024]
                        [--clip-max 5.0] [--ref 원본.png]

검사:
  - 크기/비율: --aspect 비율과 1% 이상 다르면 FAIL, 짧은 변 < --min-side 면 WARN
  - 하이라이트 클리핑(블룸 탐): 밝기 >= 250 픽셀 비율이 --clip-max(%, 기본 5) 넘으면 WARN
    (원래 밝게 빛나는 렌더도 있어 절대값으로는 FAIL 안 함)
    --ref 원본을 주면 원본 대비 증가량 비교: 원본보다 2%p 넘게 늘면 FAIL
  - 파일명 ASCII: Codex --image 입력용 파일명이 ASCII 아니면 WARN
종료 코드: FAIL 있으면 1, 없으면 0.  (pip install pillow numpy)
"""
import sys, os, argparse
from PIL import Image
import numpy as np

EXT = ('.png', '.jpg', '.jpeg', '.webp')


def clip_ratio(img):
    a = np.asarray(img.convert('L'), dtype=np.uint8)
    if img.mode in ('RGBA', 'LA'):
        alpha = np.asarray(img.getchannel('A'))
        a = a[alpha > 10]
    if a.size == 0:
        return 0.0
    return float((a >= 250).sum()) * 100.0 / a.size


def parse_aspect(s):
    if s == 'any':
        return None
    w, h = s.split(':')
    return float(w) / float(h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--aspect', default='any')
    ap.add_argument('--min-side', type=int, default=1024)
    ap.add_argument('--clip-max', type=float, default=5.0)
    ap.add_argument('--ref', default=None)
    o = ap.parse_args()
    files = []
    for p in o.paths:
        if os.path.isdir(p):
            files += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(EXT)]
        else:
            files.append(p)
    want = parse_aspect(o.aspect)
    ref_clip = clip_ratio(Image.open(o.ref)) if o.ref else None
    fails = 0
    for f in files:
        msgs = []
        try:
            im = Image.open(f)
        except Exception as e:
            print(f'FAIL {f}: 못 엶 ({e})'); fails += 1; continue
        w, h = im.size
        if want and abs((w / h) - want) / want > 0.01:
            msgs.append(('FAIL', f'비율 {w}x{h} ≠ {o.aspect}'))
        if min(w, h) < o.min_side:
            msgs.append(('WARN', f'짧은 변 {min(w, h)} < {o.min_side}'))
        c = clip_ratio(im)
        if c > o.clip_max:
            msgs.append(('WARN', f'하이라이트 클리핑 {c:.1f}% > {o.clip_max}% (블룸·피부 탐 확대 확인)'))
        if ref_clip is not None and c - ref_clip > 2.0:
            msgs.append(('FAIL', f'원본 대비 클리핑 +{c - ref_clip:.1f}%p (원본 {ref_clip:.1f}%)'))
        try:
            os.path.basename(f).encode('ascii')
        except UnicodeEncodeError:
            msgs.append(('WARN', '파일명 ASCII 아님 (Codex --image 입력이면 복사본 이름 바꾸기)'))
        status = 'FAIL' if any(m[0] == 'FAIL' for m in msgs) else ('WARN' if msgs else 'OK')
        fails += status == 'FAIL'
        print(f'{status} {os.path.basename(f)} {w}x{h} clip={c:.1f}%' + ''.join(f'\n   - {k}: {m}' for k, m in msgs))
    print(f'== {len(files)}장 검사, FAIL {fails}')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
