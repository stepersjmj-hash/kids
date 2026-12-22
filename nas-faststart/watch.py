"""NAS 영상 폴더를 지켜보다가 새 mp4 를 "빠른 시작"(목차를 맨 앞에)으로 바꾼다. 다시 압축하지 않아 화질은 그대로.

- 60초마다 폴더를 훑는다. 크기·시각이 QUIET 초 동안 그대로인 파일만 본다(복사 중인 파일은 건드리지 않음).
- 파일이 끝까지 온전한지(상자 구조가 파일 끝과 맞는지) 보고, 조각난 mp4 거나 목차가 뒤에 있으면 바꾼다.
- 같은 폴더에 임시 파일을 만들고 화면·소리 데이터가 원본과 같은지 대조한 뒤에만 이름을 바꿔 교체한다(백업은 안 남김).
"""
import os, subprocess, sys, time

ROOT = os.environ.get('KIDS_DIR', '/kids')
EVERY = int(os.environ.get('EVERY', 60))
QUIET = int(os.environ.get('QUIET', 90))
FF = os.environ.get('FFMPEG', 'ffmpeg')
PRE, SUF = '.faststart-', '.tmp'
seen = {}   # 경로 → 마지막으로 살펴본 (크기, 수정, 변경 시각)

def log(m): print(time.strftime('%m-%d %H:%M:%S'), m, flush=True)

def sig(p):
    s = os.stat(p)
    return s.st_size, s.st_mtime_ns, s.st_ctime_ns

def boxes(p):
    """맨 위 상자 이름들. 파일 끝과 맞지 않으면(덜 복사됨·깨짐) None"""
    out, pos, end = [], 0, os.path.getsize(p)
    with open(p, 'rb') as f:
        while pos < end:
            f.seek(pos)
            h = f.read(16)
            if len(h) < 8: return None
            n, t = int.from_bytes(h[:4], 'big'), h[4:8]
            if n == 1 and len(h) == 16: n = int.from_bytes(h[8:16], 'big')
            elif n == 0 and t == b'mdat': n = end - pos
            if n < 8 or pos + n > end: return None
            out.append(t); pos += n
    return out if b'moov' in out and b'mdat' in out else None

def slow(b): return b'moof' in b or b.index(b'moov') > b.index(b'mdat')

def ff(*a):
    r = subprocess.run([FF, '-nostdin', '-v', 'error', *a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or r.stderr.strip(): raise RuntimeError((r.stderr.strip() or f'ffmpeg {r.returncode}')[:300])
    return r.stdout

def hashes(p): return ff('-i', p, '-map', '0', '-c', 'copy', '-f', 'streamhash', '-')

def convert(p, before):
    tmp = os.path.join(os.path.dirname(p), PRE + os.path.basename(p) + SUF)
    try:
        t = time.time()
        ff('-y', '-i', p, '-map', '0', '-c', 'copy', '-movflags', '+faststart', '-f', 'mp4', tmp)
        b = boxes(tmp)
        if not b or slow(b): raise RuntimeError('바꾼 파일의 구조가 이상함')
        if hashes(p) != hashes(tmp): raise RuntimeError('화면·소리 데이터가 원본과 다름')
        with open(tmp, 'rb+') as f: os.fsync(f.fileno())   # 디스크에 다 쓴 뒤 교체
        st = os.stat(p)
        if hasattr(os, 'chown'): os.chown(tmp, st.st_uid, st.st_gid)   # chmod 는 시놀로지 ACL 을 지우므로 하지 않는다
        os.utime(tmp, ns=(st.st_atime_ns, st.st_mtime_ns))
        if sig(p) != before: raise RuntimeError('바꾸는 동안 원본이 달라짐 — 다음에 다시')
        os.replace(tmp, p)
        log(f'바꿈 {os.path.relpath(p, ROOT)} ({before[0] / 1e6:.0f}MB, {time.time() - t:.0f}초)')
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def scan():
    live = set()
    for d, sub, files in os.walk(ROOT):
        sub[:] = [x for x in sub if x[0] not in '@#.']   # @eaDir·#recycle
        for n in files:
            p = os.path.join(d, n)
            if n.startswith(PRE) and n.endswith(SUF): os.remove(p); continue   # 바꾸다 꺼져서 남은 임시 파일
            if n[0] == '.' or not n.lower().endswith(('.mp4', '.m4v')): continue
            live.add(p)
            try:
                s = sig(p)
                if seen.get(p) == s: continue
                now = time.time()
                if now - max(s[1], s[2]) / 1e9 < QUIET: continue
                b = boxes(p)
                if b is None: log(f'건너뜀(덜 복사됐거나 깨진 파일) {os.path.relpath(p, ROOT)}')
                elif slow(b): convert(p, s); s = sig(p)
                seen[p] = s
            except FileNotFoundError: pass
            except Exception as e:
                log(f'실패(원본 그대로) {os.path.relpath(p, ROOT)}: {e}')
                try: seen[p] = s if sig(p) == s else None
                except OSError: pass
    for p in set(seen) - live: del seen[p]
    return len(live)

if __name__ == '__main__':
    if not os.path.isdir(ROOT): sys.exit(f'폴더가 없음: {ROOT}')
    log(f'시작: {ROOT} ({EVERY}초마다)')
    first = True
    while True:
        try:
            n = scan()
            if first: log(f'영상 {n}개 확인함'); first = False
        except Exception as e: log(f'훑기 실패: {e}')
        time.sleep(EVERY)
