# kids — 아이용 유튜브 개인 재생목록 (웹 이름 "하이쮸 플레이어"(2026-11-04, 전엔 "하이쮸 재생목록"), TV 런처 이름은 "하이쮸". 2026-10-10 "우리집 재생목록"에서 변경. 드라이브 동기화 파일 이름은 예전 그대로)

내가 고른 유튜브 영상만 연속 재생하는 정적 웹페이지. GitHub Pages(main 브랜치 루트)로 배포.

## 구성
- `index.html` — 전부 이 파일 하나 (YouTube IFrame Player API + oEmbed로 제목 조회, 외부 의존성은 Google Fonts(Jua·Gowun Dodum)뿐)
- `logo.png` — 페이지 로고·favicon (ic_launcher 에서 크림 여백을 잘라 집만 남긴 투명 PNG — 런처 PNG 를 그대로 쓰면 여백 때문에 집이 작아 보임)
- `ic_launcher.png` — 런처 아이콘 원본 (192px, 빨간 집 + 재생 삼각형. android-tv 의 mipmap-*(48~192px)·drawable(-xhdpi)/banner.png(320×180·640×360)과 같은 그림, 2026-10-10 교체)
- `icons/icon-{180,192,512}.png` + `manifest.webmanifest` — 홈 화면·앱 바로가기(아이폰, 네이버 앱)용 정사각 아이콘(크림 배경, ic_launcher 에서 생성). 투명 favicon 만 있으면 네이버 바로가기가 글자 아이콘으로 떨어짐(2026-10-28). head 에 apple-touch-icon·manifest·og:image
- mp3 다운로드(`.item .t .dl`, `downloadMp3`, PC·폰): `AUDIO_SERVERS` 순서로 `/audio?url=ID&start=초&fn=제목` 을 fetch → mp3(128k) blob 을 a[download].
  1순위 **NAS Reelsnap** `https://stepersjmj.synology.me:8443`(mjdownloader 저장소 `server.js` 의 `handleAudio`, 2026-11-04 추가 — NAS 반영은 server.js 를 `\\192.168.22.26\docker\reelsnap\` 에 덮어쓰고
  Container Manager 에서 빌드), 2순위 이 PC 의 `mp3-server.py`(`mp3.bat`, 127.0.0.1:8770, 같은 API + 예전 `/mp3?id=`). 연결 실패·404 는 다음 서버로, 그 밖의 오류는 토스트.
  서버 쪽: yt-dlp `-f bestaudio[ext=m4a]/bestaudio -x --audio-format mp3 --audio-quality 128K` (+ start 면 `--download-sections "*start-inf" --force-keyframes-at-cuts`), temp 경유.
  유튜브 오디오는 low(~50k)/medium(~130k) 두 단계뿐(256k 는 프리미엄 쿠키 필요 → 계정 위험·서버에 두지 말 것, 안 함). CORS `*` + `Expose-Headers: Content-Disposition`(파일명 `filename*=UTF-8''`).
  github.io(https) 에서 http://127.0.0.1 fetch 는 크롬이 허용(localhost 는 mixed content 예외). TV(body.app) 엔 목록 행이 없어 버튼 없음
- `tv.html` — TV 앱 APK 로 넘어가는 짧은 주소(`/kids/tv`, meta refresh + location.replace). Downloader 에 치기 쉽게
- `privacy.html` — 개인정보처리방침 (OAuth 동의 화면 프로덕션 게시에 필요. 브랜딩 페이지의 개인정보처리방침 URL = https://stepersjmj-hash.github.io/kids/privacy.html)
- `design_handoff_kids_1b/` — "아이 손" 리디자인 시안·핸드오프(README 에 토큰·치수 확정값, `CHANGES-v2.md` 가 2026-10-28 수정분, `CHANGES-v3.md` 가 2026-12-05 반영분 — 아이패드 터치·폰 바 겹침·PC 머리·스크롤 흐림·'재생 불가'). git 에는 안 올림. 화면을 고칠 땐 이 문서 기준.
  v2 의 2절(TV 골라 보기 칩을 반복·로그인만 남기기)은 **적용 안 함** — 랜덤·새로고침·도움말 칩은 사용자가 직접 요청한 것이고 랜덤은 기기별 설정이라 TV 에서 꺼야 함
- `playlist.json` — `?list=` 로 불러오는 공유 목록 (`[{id,title,start?}]`)
- `README.md` — 사용자용 사용법

## 허브 화면 (?hub=1, 2026-12-22)
- `google_ha` 저장소의 제어센터(네스트허브 2번째 판)가 이 페이지를 iframe 으로 띄운다. 앱(터치) 화면을 쓰고 자동 재생·로그인·미리 불러오기는 끈다(`HUB`).
- 부모와 postMessage: 이쪽이 `{hz:'ready'}` → 부모가 `{hz:'list', items, cats, colors}`·`{hz:'pause'}`, 이쪽이 `{hz:'state', playing}`. 부모가 아닌 창의 메시지는 무시.
- 허브에서 소리만 나고 그림이 안 보인다는 보고(2026-12-22) → `body.hub` 에서 둥근 모서리·잘라내기(`--crop`)·투명 덮개를 뺐다. 시험 화면에서 유튜브만/둥근 틀만/iframe 안은 보였고, iframe 안 + 둥근 틀은 보였다는 답이 없었다(정확히 셋 중 무엇 때문인지는 모름). 고친 뒤 허브에서 유튜브·NAS 둘 다 그림이 나온다고 사용자가 확인(2026-12-22) — 허브 화면에 이 셋을 되살리지 않는다.
- NAS 영상이 느리게 시작하던 원인(2026-12-22): 파일 대부분이 조각난 mp4(`moof` 24~40개, 전체 목차 없음)라 크롬이 재생 전에 파일 곳곳을 14~22번 나눠 읽는다. 허브는 한 번에 0.5초쯤 걸려 7~12초(작은방은 20초 넘게).
  → 빠른 시작(`-c copy -movflags +faststart`)으로 바꾸니 허브에서 0.6~1.9초. 기존 344개는 2026-12-22 에 바꿨고 그때 원본은 NAS `\\192.168.22.26\Backup\kids_video_원본`(지워도 됨). 시작 전에는 덮개에 "불러오는 중…".
- **새 영상 자동 변환**: `nas-faststart/`(compose + `watch.py`) = NAS 컨테이너 `kids-faststart`(프로젝트 `/volume1/docker/kids/kids-faststart`, go2rtc 이미지의 python3·ffmpeg 를 빌려 씀, 네트워크 없음, `kids` 영상 폴더만 쓰기).
  60초마다 훑고, 90초 동안 안 바뀐 온전한 mp4·m4v 만 바꾼다. 화면·소리 해시가 같을 때만 교체하고 백업은 안 남긴다. `watch.py` 를 고치면 NAS 폴더에 복사 후 컨테이너 재시작.
  PC 에서 시험: `KIDS_DIR=<폴더> EVERY=2 QUIET=6 FFMPEG=<ffmpeg> python nas-faststart/watch.py`. chmod 는 시놀로지 ACL 을 지우므로 쓰지 않는다.
- 목록 자동 갱신(2026-12-22): `driveSync` 가 끝날 때마다 `pushHubList` 가 Reelsnap `POST /kids/cast/hublist` 로 보낸다(로그인 필요, 페이지를 열 때 한 번 + 목록이 바뀔 때). 카드가 `GET`(X-Kids-Key)으로 읽어 postMessage 로 이 화면에 준다. 이 규약을 바꾸면 google_ha 의 카드(`_webTurn`·`_webList`)도 같이 고친다.

## NAS 영상 잠금 (2026-12-28)
- 지인 제보: `/kids/list` 와 Web Station 의 영상 파일이 로그인 없이 밖에서 열렸다(주소는 공개 소스에 있음). → 목록·영상은 **허용된 구글 로그인 또는 PIN**(스피커 기능과 같은 확인, `spkFetch`)이 있어야 한다.
- 서버(mjdownloader `server.js`): `/kids/list`·`/kids/token` 은 `handleCast.auth`, 영상은 `/kids/media?path=…&t=<토큰>`(Range). 토큰 = `만료시각.HMAC`(12시간), 키는 서버에만(`KIDS_MEDIA_SECRET`, 없으면 켤 때마다 새로). **페이지 소스에 키를 넣지 않는다.** `/kids/thumb` 은 열어 둠(google_ha 음악 표지가 `<img>` 로 바로 씀 — 목록이 잠겨 파일 이름을 알아야 함).
- 페이지: `nasTok`(localStorage `home-playlist-nastok`) · `nasToken(force, ask)`(3시간 넘게 남았으면 그대로) · `nasUrl` 이 토큰을 붙임. `playNas` 는 토큰이 있으면 그 자리에서 바로 재생, 없으면 받고 나서. video error 는 토큰을 새로 받아 한 번 다시(`nasRetryId`, 서버 재시작·만료 대비) 그다음에 bad. 못 받으면 덮개 'NAS 영상은 로그인이나 PIN 이 필요해요'(bad 안 찍음). PIN 은 PC·폰에서 세션에 한 번만 물어봄(`nasAsked`), TV·허브는 안 물어봄.
- 허브(`?hub=1`): 로그인이 없으므로 카드가 `GET /kids/cast/hublist`(X-Kids-Key) 응답의 `media` 를 `{hz:'list', …, media}` 로 넘김 → `setNasTok`. HA 에 넣어 둔 사본 목록으로 떨어지면 토큰이 없어 NAS 영상은 안 나옴.
- **폴더를 web 밖으로 옮김(2026-12-28)**: NAS `web/site/mjimage` 아래에 있던 kids 폴더 → **`docker/kids/kids-media`**. 새 영상은 이제 여기에 넣는다. 먼저 kids 폴더에 `http` 그룹 읽기 거부를 넣어 봤지만 Web Station 이 그대로 내보내서 되돌리고 옮겼다. 예전 공개 주소 두 개는 404. 옮기는 법: reelsnap·kids-faststart 정지 → DSM `SYNO.FileStation.CopyMove`(remove_src, 같은 볼륨이라 바로 끝남)·`Rename` → compose 세 개(mjdownloader, `nas-faststart/`, google_ha 의 homeassistant·music-assistant)의 볼륨 경로를 고쳐 NAS 에 올리고 `build_stream`(HA 는 1분쯤 끊기고 허브 캐스트가 꺼져 다시 띄움). `MJ_data`(앱 자동 업데이트)·mjimage 사이트는 web 에 그대로. 같은 날 사용자 요청으로 `docker/kids/` 아래에 `kids-media`·`kids-faststart` 를 모음 — DSM 프로젝트는 폴더를 옮기면 경로가 어긋나 `get` 이 2105 오류를 내므로 `SYNO.Docker.Project` `delete` 후 `create`(name, share_path `/docker/kids/kids-faststart`, content)로 다시 등록했다(프로젝트 ID 가 바뀜). 이어서 같은 web 폴더에 있던 `EnglishEgg`·`test`·`표지`(코드에서 쓰는 곳 없음)도 `docker/kids/` 로 옮김 — web 에는 mjimage 사이트 파일과 `img`·`MJ_data` 만 남음.
- 로컬 시험 함정: 로컬 서버는 썸네일 캐시가 없어 목록 937개를 그리면 ffmpeg 가 밀려 같은 호스트의 영상 요청이 한참 대기함(크롬 호스트당 6연결) → 목록을 몇 개로 줄여 시험.
- **계정·PIN 은 keys 저장소에서 관리(2026-12-28)**: 허용 메일 목록 = keys `access/kids-allow.txt`(평문) → `mjkey sync kids-allow`, PIN = `KIDS_PIN` → `mjkey sync kids-pin`, 허브 키 = `KIDS_HUB_KEY` → `mjkey sync kids-hub-key`. NAS `config/` 의 세 파일은 그 결과물이라 직접 고치지 않는다(다음 sync 때 덮어써짐). 서버 코드는 그대로 — 파일을 5초마다 다시 읽어 빌드 불필요. 영상 보기와 스피커 조종 권한은 나누지 않음(가족만 씀).

## 배포
- 저장소: https://github.com/stepersjmj-hash/kids (공개)
- 주소: https://stepersjmj-hash.github.io/kids/
- main에 push하면 Pages가 자동 반영 (1~2분)

## 관련 저장소 — mjdownloader (Reelsnap 서버)
- https://github.com/stepersjmj-hash/mjdownloader (로컬 `C:\Users\stepe\Desktop\mj\mjdownloader`, 옵시디언 `프로젝트/mjdownloader 스펙.md`).
  이 페이지의 **서버 쪽 기능은 전부 거기 `server.js`(+`kids-cast.js`)** 에 있고, NAS Docker 컨테이너 reelsnap 으로 돈다(`NAS_API` = `https://stepersjmj.synology.me:8443`, 컨테이너 PORT 3100).
- kids 가 쓰는 경로: `/audio`(mp3 다운) · `/kids/list`·`/kids/token`·`/kids/media`·`/kids/thumb`(NAS 영상) · `/kids/remote/poll`·`/send`(TV로 보내기) · `/kids/cast/*`(스피커로 듣기·스피커 루틴).
  페이지는 GitHub Pages(push 로 끝), 서버는 따로 반영 — 서버 경로를 바꾸면 **두 저장소를 같이 고치고 같이 문서화**.
- NAS 반영: 바뀐 server.js·kids-cast.js(·docker-compose.yml)를 `\\192.168.22.26\docker\reelsnap\` 에 덮어쓰고 Container Manager 에서 정지 → 빌드 → 시작
  (권한 분류기가 Claude 의 NAS 복사를 막으므로 **사용자가 직접** 복사·빌드). 설정 파일(`config/kids-cast-allow.txt` 등)은 볼륨이라 빌드 불필요.
- 로컬 시험: mjdownloader 에서 `$env:PORT=3199; $env:KIDS_REMOTE_TEST='1'; node server.js` → 페이지 `?nas=http://127.0.0.1:3199` (아래 각 절 참고).
- mjdownloader 쪽 규칙: 수정 전에 계획을 말하고 확인받기, 작업 후 그쪽 README·NAS_DEPLOYMENT.md 갱신.

## TV로 보내기 (리모컨식 캐스트, 2026-11-23)
- 폰·PC 페이지(remote) → Reelsnap 중계(mjdownloader `server.js` 의 `/kids/remote/poll`·`/send`, `REMOTE_API` = `NAS_API`) → TV 앱 페이지(tv, TVAPP). 채널 = 구글 계정(서버가 Bearer 토큰을 tokeninfo 로 확인해 `sub`) → 짝짓기 없음, 둘 다 로그인 필요.
  전송은 긴 폴링(25초) — DSM 리버스 프록시가 SSE 를 버퍼링할 수 있어서. `remoteLoop()`: TV 는 늘, remote 는 화면 보일 때만. since=-1 첫 응답의 msgs 는 버림(지난 명령 재생 방지).
- remote: `#btnCast`(TV 가 online 일 때만 보임, body.app 에선 숨김, 폰은 34px 원) → `castOn`/`casting()`. 켜면 `playIndex`·`step`·`togglePlay`·막대 이동을 가로채 `castSend({type:'play'|'step'|'toggle'|'seek'})`,
  화면은 `tvState`(TV 가 보낸 {id,title,cur,dur,playing,rate}, 서버 `tvAge` 로 이 기기 시계 `at` 에 맞춤)로 `castPaint`(덮개 '📺 TV에서 재생 중', 제목·시간·⏯ 아이콘). 다시 켤 때 이 화면에서 실제로 보던 중일 때만 그 영상을 보냄(아니면 'hello' — TV 영상을 처음부터 다시 틀지 않게).
- tv: `tvHandle(m)` — play 는 목록에 없으면 `m.item` 으로 추가, 보낸 쪽 카테고리(`m.cat`, 그 영상이 안 든 카테고리면 전체)로 `setCat` 후 `playIndex`. 상태는 리모컨이 붙어 있을 때(`remoteOnline`, 서버 응답)만 `tvReport()` — `setPlayIcon` 때마다(400ms 디바운스) + 5초마다.
- 로컬 시험: mjdownloader 에서 `PORT=3199 KIDS_REMOTE_TEST=1 node server.js`, 두 탭 `/?nas=http://127.0.0.1:3199`·`/?app=1&nas=…` 에서 `driveSync = async()=>{}; gToken='test:me'; gTokenExp=Date.now()+36e5`
  (driveSync 를 막지 않으면 가짜 토큰으로 드라이브 401 → gToken 이 지워짐). 같은 출처라 두 탭이 localStorage 를 공유함에 주의
- NAS 반영: server.js 를 `\\192.168.22.26\docker\reelsnap\` 에 복사 → Container Manager 에서 reelsnap 프로젝트 빌드(정지 → 빌드 → 시작)

## 스피커로 듣기 (2026-12-10)
- 페이지 `#btnSpk`(#tools 맨 앞, body.app 숨김) → `#spkDlg`(`openSpk`: `/kids/cast/devices` 목록·음량 `#spkVol`·`#spkStop`) → `spkChoose(d)` 가 `spk={id,name}`(세션 한정, castOn 끔) 로 켬.
  `casting()` = (castOn || spk) && !TVAPP 라 TV로 보내기의 가로채기(`castPlay`/`castSend`)가 spk 면 `spkPlay(i,t)`(지금 `order` 를 통째로 {id,title,start,rate} 목록 + pos + loop 로 POST) / `spkCtl`(toggle·step→next/prev·seek)로 감.
  상태는 `spkState`(1.5초 폴링 `/kids/cast/state`, 화면 보일 때만) — `castState()` 가 spk 면 spkState, 아니면 tvState 를 줘서 castTimes·castPaint 가 같이 씀. TV 버튼(castToggle)은 spk 를 놓기만 함(스피커는 계속).
- 서버 = mjdownloader `kids-cast.js`(의존성 없음: mDNS legacy unicast 로 `_googlecast._tcp` 찾기 + Cast v2 TLS/protobuf 직접 구현, Default Media Receiver CC1AD845) + server.js `castMp3`(유튜브 yt-dlp·`nas:` 는 /kids 볼륨 파일을 ffmpeg 로 mp3, `/tmp/reelsnap_cast` 최근 60개 캐시).
  스피커는 **랜 주소** `http://<서버 랜 IP>:<PORT>/kids/cast/media?k=` 로 받아 감(TLS 연결의 localAddress, `CAST_MEDIA_BASE` 로 바꿈) — DDNS 는 스피커가 구글 DNS 를 써서 헤어핀이 필요해 피함. 큐는 서버가 들고 IDLE/FINISHED 면 다음 곡, PLAYING 이면 다음 mp3 미리 만듦.
  허용: 토큰 메일이 `KIDS_CAST_ALLOW` 또는 NAS `/docker/reelsnap/config/kids-cast-allow.txt`(git 제외)에 있어야 함(없으면 403).
  또는 **PIN**(2026-12-11): `config/kids-cast-pin.txt` 첫 낱말 ↔ 헤더 `X-Kids-Pin`(server.js CORS Allow-Headers 에 추가). 페이지 `spkPin`(localStorage `home-playlist-spkpin`), `spkAuthed()` = loggedIn() || spkPin 이 스피커·루틴의 loggedIn() 자리를 대신, `askSpkPin`(prompt) — 401/403 에 `pin:true` 면 물음, `badPin` 이면 기억한 PIN 지움(잠금 문구 땐 유지). 서버 잠금: IP 5번/10분, 전체 20번/1시간 테스트 토큰(`KIDS_REMOTE_TEST=1`)은 통과.
  config/ 는 compose 볼륨(`./config:/app/config:ro`, 2026-12-11) → 파일만 고쳐 올리면 빌드 없이 5초 안에 반영(파일 하나만 바인드하면 SMB 덮어쓰기 때 새 파일이 안 보여 폴더째).
- 로컬 시험(2026-12-10 확인: 기기 8개 찾기, 미니스피커로 NAS mp3 재생·일시정지·이동·끝나면 다음·정지·음량): `$env:PORT=3199; $env:KIDS_REMOTE_TEST='1'; $env:KIDS_DIR='\\192.168.22.26\docker\kids\kids-media'; node server.js` → 페이지 `?nas=http://127.0.0.1:3199` + 가짜 토큰(TV로 보내기 시험과 같음).
  스피커로 시험할 땐 음량을 먼저 낮추고 끝나면 되돌릴 것.
- **함정(2026-12-10, 해결)**: NAS 에서 스피커 0개(진단 '받은 응답 0개') = **DSM 방화벽**. Bonjour(5353)만 허용하면 응답 5개(자기 질의)뿐 — 스피커는 질의한 임시 포트로 답함 → 방화벽 규칙 '포트 모두 · 소스 서브넷 192.168.22.0/24 · 허용'(거부 규칙보다 위)으로 해결, 8대 자동 발견.
  방화벽을 못 바꿀 때 대체 = NAS `/docker/reelsnap/kids-cast-devices.txt` 수동 목록(id `m:IP:포트`, 지금은 안 씀).
  유튜브 플레이어 안의 '기기로 전송'(크롬 자체 캐스트)은 PC 가 직접 찾는 것이라 이 기능과 무관 — 그게 된다고 NAS 가 찾는 건 아님
- **함정(2026-12-12)**: 주말 아침 루틴(멀티룸 그룹, 유튜브 5곡)이 한 곡만 나오고 멈춤 = 그룹 문제가 아니라 **NAS yt-dlp 가 낡아(2026.08.19) 키즈 영상 mp3 를 못 만든 것**(일반 영상은 됨, `/health` 는 정상) + 서버가 변환 실패 때 다음 곡으로 안 넘어가던 것. 첫 곡이 나온 건 캐시 덕으로 추정(컨테이너 로그로는 확인 못 함).
  확인법: `curl https://stepersjmj.synology.me:8443/audio?url=<영상 ID>` 가 6초 만에 500 '오디오 내려받기 실패 (yt-dlp)'. 해결: NAS 의 `yt-dlp` 를 최신 `yt-dlp_linux` 로 바꿔 빌드(mjdownloader NAS_DEPLOYMENT.md).
  서버 보강(kids-cast.js `playFailed`): 곡 문제(mp3 실패·LOAD_FAILED)는 1초 뒤 다음 곡, 연결 문제는 3초 뒤 같은 곡, 연속 5번(짧은 목록은 한 바퀴)/3번이면 멈춤. `preloadNext` 는 같은 곡을 한 번만 시도.
  소리 없이 시험: kids-cast.js 를 임시 폴더에 복사 + `config/kids-cast-devices.txt` 에 `127.0.0.1:18009 가짜스피커` + `KIDS_CAST_NO_MDNS=1` 로 가짜 Cast 수신기(TLS 서버, 프레임 함수는 kids-cast.js 의 varint~decodeMsg 재사용)에 붙여 확인
- 아침 루틴 스피커(2026-12-10): `routine.spk` = {id, name, volume?}(드라이브 동기화되는 routine JSON 에 그대로). 루틴 창 `#rtSpk`(📺 TV 앱 = '' / 스피커 목록은 열 때 `/kids/cast/devices`)·`#rtVol`(''= 그대로, 10~100%).
  스피커면 `pushRoutine` 이 TV 앱엔 {on:false}(TV 안 켬, 흉내 모드 ⏰ 도 안 그림), `pushSpkRoutine()` 이 `POST /kids/cast/routine` {on,time,days,cat,dev,devName,volume,tz,items(그 카테고리 전체 순서)} — 보낸 내용 서명 `spkRtSig`(메모리만 → 페이지 열 때마다 한 번 보냄, 서버 재빌드 대비)가 같으면 안 보냄. 호출: pushRoutine(로드·드라이브 변경)·저장(now — 꺼짐도 보냄)·1분마다.
  **2026-12-11 루틴은 집에 하나**: 서버 `RT={setting,at,rt}` 하나(계정별 아님). 페이지 `rtSetting(routine)` 을 `POST /kids/cast/routine {mode,setting,tz,items}` — mode 'save'(루틴 창 저장·renameCat·deleteCat), 'items'(설정이 서버와 같을 때만 곡 목록), 'init'(서버에 없을 때만).
  `pullRoutine()`(2.5초 뒤·visibilitychange·1분마다·루틴 창 열기 전 최대 1.5초) → 서버 setting 이 다르면 `adoptRoutine` 이 routine 을 바꿔 save()(→ 드라이브 → 그 계정 TV 앱) + pushRoutine. 'items' 가 거절되면(ok:false) 서버 것을 따름 → 예전 루틴을 든 기기가 못 덮어씀.
  로컬 확인: 출처가 다른 두 탭(localhost:8765 / 127.0.0.1:8765 = localStorage 따로)에 PIN 넣고 A 저장 → B 따라감, B 수정 → A 의 옛 값 items 푸시는 거절되고 A 가 따라감, A 끄기 → B 꺼짐.
  (예전) 서버(kids-cast.js): 계정(sub)별 하나, `kids-cast-routines.json`(이미지 안 /app, git 제외)에 저장, 15초마다 tz 기준 HH:MM·요일 맞으면 하루 한 번(`last`=날짜) 음량 맞추고 queue=items·loop 로 playAt(0). `GET /kids/cast/routine` = 요약+next.
  로컬 확인(2026-12-10): 2분 뒤로 저장 → 그 분에 미니스피커가 10% 로 재생 시작, 끄고 저장하면 서버에서 지워짐 이 PC 의 winget yt-dlp 는 유튜브가 전부 'not available' 이라 유튜브 곡은 NAS 에서 확인

## 아침 루틴 (2026-12-09, TV 앱 v1.6)
- 페이지: `routine` = {on, time:'HH:MM', days:[0..6, 0=일 — 빈 배열 = 매일], cat}(localStorage `home-playlist-routine`). PC·폰 도구 줄 `#btnRoutine` → `#routineDlg`(`openRoutine`), 켜져 있으면 버튼 `.on`.
  드라이브 파일에 `routine`, 서명 `stateSig(arr, cs, col, rt)` 4번째 인자(JSON). 원격만 바뀜 = 원격 값(예전 파일엔 키가 없으면 로컬 유지), 둘 다 = 로컬. renameCat·deleteCat 이 routine.cat 을 따라 바꿈.
  TV: `pushRoutine()`(load 뒤·드라이브에서 바뀌어 들어올 때) → `KidsTV.setRoutine(json)`(v1.5 이하는 함수 없음 → 무시). 알람으로 켜지면 앱이 `window.kidsTvRoutine()` → 창 닫고 `setCat(cat)` + `rebuildOrder` + `orderPos=-1` + `step(1)`(플레이어 준비 전이면 1초씩 30번 재시도).
- 앱(`Routine.kt`): `save()` 가 SharedPreferences `routine` 에 두고 `schedule()` = `setAlarmClock`(정확 알람 불가면 setAndAllowWhileIdle) + **Activity PendingIntent**(extra `routine`, API 34+ 는 creator BAL 허용 옵션). `BootReceiver`(BOOT_COMPLETED·MY_PACKAGE_REPLACED)가 다시 걸고, onCreate·알람 뒤에도 다음 날로 다시 계산.
  MainActivity: `launchMode=singleTask`·`turnScreenOn`·`showWhenLocked`, `onNewIntent`/onCreate 의 `checkRoutine` → `routinePending` → 페이지 로드 4초 뒤(또는 이미 떠 있으면 1.5초 뒤) `runRoutine()`(pageReady 아니면 onPageFinished 가 다시 부름).
  권한: USE_EXACT_ALARM, SCHEDULE_EXACT_ALARM(≤32), RECEIVE_BOOT_COMPLETED, WAKE_LOCK, SYSTEM_ALERT_WINDOW(백그라운드 화면 띄우기가 막히면 `adb shell appops set io.github.stepersjmj.kids SYSTEM_ALERT_WINDOW allow`).
  **실제 TV 확인(2026-12-09)**: 권한 없이는 알람은 울려도 `Background activity launch blocked … BAL_BLOCK`(logcat) → `appops set … SYSTEM_ALERT_WINDOW allow` 후 `BAL_ALLOW_SAW_PERMISSION` 으로 떠서 카테고리 재생·다음 날로 다시 걸림 확인. **설치한 TV 마다 이 appops 한 번 필수**. 리모컨으로 전원을 끈(대기) 상태에서 TV 가 CEC 로 켜지는지는 미확인. 시험: 루틴을 2~3분 뒤로 저장 → TV 앱 한 번 열어 받기 → 홈으로 나가 기다리기. `adb shell dumpsys alarm | findstr stepersjmj` 로 알람 확인

## 로드맵
- B: PC 크롬 탭 전송으로 크롬캐스트 재생 (→ 대신 'TV로 보내기' 구현)
- A(구현됨, `android-tv/`): Chromecast with Google TV에 WebView로 이 페이지를 띄우는 Android TV 앱(ADB 사이드로드)
- 대안 C: pychromecast YouTubeController로 TV의 공식 YouTube 앱 원격 조종 (미검증)

## Google 로그인 (방법 1)
- Google Cloud 프로젝트 `kids-player`, YouTube Data API v3, OAuth 동의 화면 **프로덕션 게시됨(2026-10-09, 심사 안 받음)**
  → 아무 구글 계정이나 로그인 가능. `youtube.readonly` 는 민감 범위라 가져오기 팝업에 "확인되지 않은 앱" 경고가 뜨며 고급 → 이동으로 진행.
  브랜딩: 홈페이지 https://stepersjmj-hash.github.io/kids/, 개인정보처리방침 /privacy.html (로고는 올리지 말 것 — 브랜드 심사 요구됨)
- 웹 클라이언트 ID는 `index.html` 의 `GOOGLE_CLIENT_ID` (공개 값). secret 은 쓰지 않으며 저장소에 넣지 말 것
- 승인된 JavaScript 원본: `https://stepersjmj-hash.github.io`, `http://localhost:8765` — 포트 바꾸면 콘솔에도 추가
- GIS 토큰 클라이언트(팝업). `requestAccessToken` 은 클릭 핸들러에서 동기 호출해야 팝업 차단을 피함 → GIS는 시작 시 미리 로드
- 좋아요: `videos?myRating=like`, 재생목록: `playlists?mine=true` → `playlistItems` (50개씩 페이지네이션)
- 로컬 실행: `serve.bat` (python http.server 8765, 127.0.0.1 바인딩). Claude 앱 브라우저 패널은 `.claude/launch.json` 의 `kids` 로 같은 서버 실행

## 로그인 UI
- 로그인 범위: `openid email profile drive.file drive.appdata`. **youtube.readonly 는 drive.file 과 한 요청에 못 넣음**
  (invalid_request "cannot be requested together") → 유튜브 가져오기는 별도 토큰 클라이언트(`ytClient`/`ytToken`, 메모리만). 두 클라이언트 모두
  `include_granted_scopes: false` 필수 (기본값 true 면 예전에 허용한 권한이 합쳐져 같은 오류)
- 계정 표시는 userinfo(v3)
- 프로필은 토큰과 함께 localStorage `home-playlist-gprofile` (로그아웃·401 시 삭제)
- 로그아웃 = 로컬 토큰 삭제만 (revoke 안 함 → 재로그인 때 동의 화면 생략). drive base 는 유지

## 구글 드라이브 동기화
- 범위 `drive.file` (Drive API 사용 설정 필요). 내 드라이브 루트의 `우리집 재생목록 (동기화).json` = `{updatedAt, items:[{id,title,start?,rate?,cat?}], cats:[이름…]}`
  — 같은 Cloud 프로젝트의 웹·TV 클라이언트가 같이 접근. 예전 appDataFolder/playlist.json 은 첫 동기화 때 자동 이전(웹만 drive.appdata 유지)
- 기기별 마지막 동기화 상태를 localStorage `home-playlist-drive-base` 에 두고 3-way 병합(`mergeLists`):
  한쪽만 바뀌면 그쪽을 채택, 둘 다 바뀌면 로컬 + 원격 추가분 − 원격 삭제분
- 동기화 트리거: 로그인 직후, 영상 구성/순서 변경 시 1.5초 디바운스(`save()` 의 id 서명 비교 — 제목·설정 변경은 제외),
  화면 복귀(visibilitychange), 1분 주기
- 아동용(MFK) 영상은 유튜브 재생목록 저장·좋아요 기록이 막혀 있어 이 동기화가 주 경로
- 테스트: 로그인 없이 브라우저 콘솔에서 `fetch` 를 가짜 드라이브로 바꾸고 `gToken`/`gTokenExp` 설정 후 `driveSync()` 호출

## ?add= (아이폰 단축어 · PC 북마클릿)
- `?add=URL[ 공백 URL…]` → 추가 후 URL에서 add 제거. BroadcastChannel('kids-playlist') 로 열린 탭에 먼저 넘기고
  700ms 안에 ack 오면 이 탭은 window.close() (안 닫히면 새로고침) — 오래된 목록으로 localStorage 덮어쓰기 방지
- 액세스 토큰은 만료 시각까지 localStorage `home-playlist-gtoken` 에 저장 (새 탭에서도 바로 동기화). 401이면 삭제
- 북마클릿 href 는 index.html #bookmarklet (배포 주소 하드코딩)

## TV 앱 (android-tv/)
- Kotlin 단일 Activity(`MainActivity.kt`): WebView 로 `https://stepersjmj-hash.github.io/kids/?tv=1` 로드.
  재생·목록·동기화는 전부 페이지 담당 → **페이지만 고치면 앱 재설치 없이 반영** (WebView 캐시 최대 10분)
- 로그인: WebView 안 구글 로그인은 차단됨 → OAuth **기기 코드 흐름**(QR + google.com/device), 범위
  `openid email profile drive.file` (기기 코드 흐름은 drive.appdata 불가 → "Invalid device flow scope"). refresh token 은 SharedPreferences, 액세스 토큰은
  `window.kidsTvToken(t, exp)` 로 페이지에 주입(만료 10분 전 갱신). 페이지의 login/logout 은 `window.KidsTV` 로 앱 호출
- 리모컨: WebView 기본 포커스 이동이 방향키를 먹으므로 앱 `dispatchKeyEvent` 에서 가로채 `window.kidsTvKey(key)` 로 전달.
  뒤로 키는 `window.kidsTvBack()` (목록 닫았으면 true). 페이지 키 처리는 `handleKey()` 하나로 통일
- 앱(body.app)에서 ←/→ = 바의 네 버튼(이전·재생·다음·전체화면) 포커스 이동(`barIdx`/`barMark`, 노란 링 .kfocus — `barButtons()` 는 #bar 안 **보이는** button 만 세므로
  칩 버튼은 body.app 에서 display:none, #btnFull 만 `body.app #bar #btnFull` 로 다시 살려 오른쪽 아래 원 버튼으로 absolute 배치. #btnReload 는 PC 칩·폰 원 버튼, TV 는 골라 보기 칩). 가운데 = 그 버튼 클릭. ↑↓ = 골라 보기(#tvList).
  PC 키보드는 ←/→ 이전/다음 그대로
- 2026-12-09(앱 v1.7): 골라 보기 칩의 도움말·새로고침도 아이콘(`ICON.help/reload`, 카테고리 탭 자리 확보) + **새 버전 칩**(SIM 아니면 늘: GitHub releases/latest `tv-vX.Y` 를 `appLatest` 로 받아 `KidsTV.version()` 보다 새로우면 빨간 글자 칩 '새 버전 vX.Y', 아니면 아이콘 — 누르면 `KidsTV.checkUpdate()` = `Updater.check(force, manual)`(최신·실패도 토스트), v1.6 이하 앱은 강제 종료 안내)
  + **로그인 칩**: 상태는 `tvLoggedIn()` = `KidsTV.isLoggedIn()`(refresh token 유무, v1.7+ — 액세스 토큰이 잠깐 만료돼도 로그인됨) 없으면 loggedIn(). 로그인됨 = 프로필 사진(없으면 ICON.user) + `accountName()`(given_name/이름/메일 앞), 누르면 `askLogoutTv`(확인 창) / 안 됨 = 점선 '로그인 안 됨' → KidsTV.login.
  홈 오른쪽 위 `#appLogin`(같은 `loginChip()` 내용·동작, 흉내+터치는 숨김, 최대 112u 말줄임): 리모컨 = 오른쪽 목록 맨 위(sideSel 0)에서 ▲ 또는 목록이 비었으면 전체화면 버튼에서 ▲ → `loginEnter()`(`loginFocus`, .kf 노란 링), ▼ 목록·◀/↩ 바(`loginExit`, kidsTvBack 도 봄)·● 클릭. 로그아웃은 앱이 조금 뒤 정보를 지우므로 400ms 뒤 다시 그림.
  골라 보기를 열면(`tvShow`) 재생 중이면 멈추고(`listPaused`/`listPausedIdx`), 영상을 안 고르고 닫으면(`tvHide`, 60ms 뒤 idx 가 그대로·PAUSED 일 때만) 이어 재생. 원래 멈춰 있었으면 그대로
  골라 보기 영상 칸에서 ● 빠르게 2번(`enterPress` 세 번째 인자 double) → `tvToCats()` = 칩 줄의 지금 카테고리 탭으로 포커스(2026-12-09). 1번 = 재생, 3번 = 삭제 확인 그대로
  확인 창 #confirm 은 `askConfirmTv(head, sub, yes, onYes)` 로 일반화(삭제·로그아웃). 홈 전체화면 버튼 왼쪽(right 74u, bottom 35u — 2026-12-09 오른쪽 아래에서 옮김) `#appVer` '앱 v1.7 (· 새 버전 v1.8)' + 알람이 걸려 있으면 오른쪽에 ⏰ 다음 시각('07:30'·'내일 07:30'·'금 07:30', `ICON.alarm`) — 앱이 실제로 건 알람 `KidsTV.routineNext()`(v1.6+, ms), 흉내 모드는 `routineNextLocal(routine)`. pushRoutine 600ms 뒤·1분마다 다시 그림 — v1.6 이하는 '앱 v1.6 이하', 흉내는 '흉내 모드'
  시험: index.html 앞에 가짜 KidsTV(version·isLoggedIn·checkUpdate)를 끼운 임시 사본(_test*.html, 커밋 금지)을 열어 확인
- 골라 보기: 맨 위 칩 줄(`tvChips()`: 🔁반복·🔀랜덤(아이콘 칩 `.chip.ico`, `ICON.repeat/shuffle`, 켜짐 .on 초록, 누르면 토스트)·도움말(#help 레이어, 가운데·뒤로로 닫힘, `helpOpen` 이 handleKey/kidsTvBack 에서 confirm 다음 순서)·새로고침·(앱)로그인↔프로필 사진+로그아웃(`updateAuthUI` 가 열린 골라 보기를 다시 그림) — 셔플·전체화면 칩은 시안 2판에서 뺌, 새로고침은 사용자 요청으로 복귀) + 3×2 격자(`TV_PAGE`=6, 페이지 점). 상태 `tvSel`(-1 = 칩 줄, `tvChip` 번째) /
  `tvPage`. `tvKey()` 가 2D 이동: ↓ 다음 줄(마지막 줄이면 다음 페이지, 끝이면 칩 줄로 순환), ↑ 첫 줄에서 칩 줄, 칩 줄에서 ↑는 마지막 영상, ←/→ 는 전체 순환.
  반복·셔플 칩은 눌러도 안 닫힘(`keep`)
- 앱 전체화면 = `body.full`(#frame 을 fixed 로 화면 가득, 나머지 숨김). 바의 전체화면 버튼으로 켬. 뒤로 순서: 골라 보기 닫기 → 전체화면 해제 → 앱의 "한 번 더 누르면 종료"
- PC 로고 줄 오른쪽: #btnTv(TV 모드 토글, 바에서 이동)·#btnApp(?app=1 로 이동). body.app 에선 숨김
- PC 에서 앱 화면 흉내: `?app=1` (가짜 `KidsTV` 주입 → TVAPP=true, 로그인은 토스트만, `html.sim` 으로 창 가운데 16:9 상자(960×540u)에 그려 TV 와 같은 비율).
  실제 TV(1920×1080, 밀도 2 → CSS 960×540)와 남는 차이는 글꼴 렌더링뿐(adb screencap 으로 비교 확인). 흉내 모드는 `saveSettings()` 가 tv 값을 원래대로 저장해 PC 화면을 오염시키지 않음
- ←/→ 연속 누름(`ARROW_WAIT` 200ms 안): 2번 10초 · 3번 30초 · 이후 +10초 (`seekTotal`/`seekByTotal`), 한 번 누름은 200ms 지연 후 실행. 연속 seek 는
  `seekBase + seekSum` 으로 계산 (seekTo 직후 getCurrentTime 이 안 바뀌어 누적이 안 됐던 문제)
- ◀▶ 길게(앱 v1.5+, `dispatchKeyEvent` 의 DPAD_LEFT/RIGHT 분기 — 그 전엔 반복 입력을 버렸음): 처음 누름은 그대로 `ArrowLeft/Right`, 1초 `ArrowLeftHold`(안내 토스트 + `arrowUndo` 로 첫 누름의 포커스 이동 되돌림),
  3초 `ArrowLeftLong`(= `step(∓1)`), 1~3초에 떼면 `ArrowCancel`. handleKey 맨 앞에서 처리, 창·골라 보기·전체화면이면 무시. 흉내 모드는 키보드 ◀▶ 누르고 있기(반복 keydown 은 삼킴)
- 가운데 버튼 길게(앱 v1.4+, `dispatchKeyEvent`): 떼는 순간 `Enter`, 0.5초 넘게 누르면 `EnterHold`(안내 토스트), 2초 넘으면 `EnterLong`(골라 보기 순서 바꾸기 `tvMoveStart`), 0.5~2초에 떼면 `EnterCancel`.
  순서 바꾸기 모드(`tvMove`): ◀▶ ±1, ▲▼ ±3 → `moveItem` 즉시 반영, ● 확정, ↩ `tvMoveCancel`(시작 때 스냅샷 `tvMoveSnap` 으로 복원). 흉내 모드는 키보드 Enter 길게 누르기로 같은 신호 생성
- 가운데 버튼 연타(`ENTER_WAIT` 320ms, `enterPress`): 3번 = 삭제 확인(`askDeleteTv` — 재생 화면은 idx, 골라 보기는 tvSel). 한두 번 누름은 320ms 뒤 그 횟수만큼 실행.
  확인 창(#confirm)은 `confirmKey` 로 ←/→ 취소·삭제(.sel 링), 가운데 실행, 뒤로 취소(`kidsTvBack` 이 먼저 봄). 지금 영상을 지우면 `deleteAndContinue` 가 다음 영상(peekNext) 재생
- Chromecast 리모컨엔 **메뉴 키 없음** → 로그인 화면 새 코드는 가운데 버튼
- 페이지 최신화: 앱이 `?_v=시각` 붙여 로드, 10분 넘게 백그라운드였다 돌아오면 재로드, `KidsTV.reload()`(🔄). `settings.last` 로 보던 영상부터 이어 재생
- TV용 OAuth 클라이언트(유형 "TV 및 제한된 입력 기기")의 ID/secret 은 `android-tv/local.properties`
  (`tv.clientId`, `tv.clientSecret`) — git 제외. 공개 저장소에 절대 커밋하지 말 것.
  원본은 keys 저장소(`KIDS_TV_CLIENT_ID`·`KIDS_TV_CLIENT_SECRET`, 2026-12-28): 다른 PC 에서는 `sdk.dir` 줄만 적은 local.properties 를 두고 `mjkey sync kids-tv-build`(터미널에서 직접)로 채운다
- 프로덕션 게시 전(테스트 모드)에 받은 refresh token 은 7일 만료가 붙어 있음 → 게시 후 TV 에서 다시 로그인해 새 토큰을 받아야 만료 없음

### 빌드·설치
- **배포**: GitHub Releases (`gh release create tv-vX.Y app-release.apk#kids-tv.apk`). 고정 주소
  `https://github.com/stepersjmj-hash/kids/releases/latest/download/kids-tv.apk` 를 TV 의 Downloader 앱에 넣어 설치(README). 에셋 이름은 꼭 `kids-tv.apk` 로.
  Downloader 숫자 코드 **7491178**(aftv.news/7491178, AFTVnews 단축 서비스 → 위 고정 주소). 짧은 주소 /kids/tv 도 같은 곳
  앱 소스(`android-tv/`)가 바뀐 경우에만 새 릴리스 — 페이지 변경은 재배포 불필요. versionCode/versionName 은 `app/build.gradle.kts`
- **앱 업데이트 알림(v1.5+, `Updater.kt`)**: 켤 때(5초 뒤)·화면 복귀 때(6시간에 한 번) `api.github.com/.../releases/latest` 의 `tag_name`(**`tv-v` 로 시작해야 함**)을 `BuildConfig.VERSION_NAME` 과 비교 →
  새것이면 AlertDialog(릴리스 노트 `body` 앞 300자 표시 — 노트는 짧게 아이 부모가 읽을 말로) → [업데이트] = API 응답 assets 의 kids-tv.apk `browser_download_url`(그 태그의 정확한 주소 — 고정 주소 latest/download 는 릴리스 직후 몇 분간 예전 버전으로 캐시됨, 없으면 고정 주소)을 `PackageInstaller` 세션에 바로 써서 commit(`InstallReceiver` 가 STATUS_PENDING_USER_ACTION 이면 시스템 확인 화면 띄움).
  `REQUEST_INSTALL_PACKAGES` 권한, 처음 한 번 `canRequestPackageInstalls()` 거짓이면 ACTION_MANAGE_UNKNOWN_APP_SOURCES 열기(안 되면 보안 설정·안내). API 31+ 는 `USER_ACTION_NOT_REQUIRED` 요청(자기가 설치한 뒤부터 확인 없이 될 수도, 미확인).
  **서명 = 이 PC 의 `%USERPROFILE%\.android\debug.keystore`** — 다른 PC 에서 빌드하면 서명이 달라 덮어쓰기 설치가 실패하니 이 PC 에서 빌드하거나 이 키를 옮겨 쓸 것(백업 권장). versionName 을 올리고 태그를 `tv-vX.Y` 로 만들어야 알림이 뜸.
  릴리스 올리기: `gh release create tv-vX.Y <파일> ...` 의 `파일#이름` 은 **표시 이름(label)만** 바꾸고 파일명은 그대로라 → APK 를 `kids-tv.apk` 로 복사한 뒤 그 파일을 올릴 것
- 도구(이 PC): `C:\Users\stepe\Android\` 에 jdk17 · Sdk(platform-tools, build-tools 35, platforms 35) · gradle-8.10.2
  (`%LOCALAPPDATA%` 는 Claude 앱 샌드박스에서 가상화되므로 쓰지 말 것)
- `local.properties` 의 `sdk.dir` 은 슬래시로: `sdk.dir=C:/Users/stepe/Android/Sdk` (역슬래시 이스케이프 실수 시 빌드 실패)
- `android-tv\build-install.bat <TV IP:포트>` = 빌드 + adb 설치. release 도 debug 키로 서명(사이드로드용)
- TV(sabrina, Android 14) 연결: 개발자 옵션 → **무선 디버깅** → "페어링 코드로 기기 페어링" → `adb pair IP:페어링포트 코드`
  → `adb connect IP:연결포트` (연결 포트는 무선 디버깅 화면 상단, TV 재부팅/디버깅 재시작 시 바뀜). 5555 포트는 거부됨
- 테스트 훅: `adb shell am start -n io.github.stepersjmj.kids/.MainActivity --es url "'https://...?tv=1&add=...'"`
  화면 확인 `adb exec-out screencap -p > x.png`, 키 `adb shell input keyevent KEYCODE_DPAD_DOWN`
- **테스트 후 `adb shell pm clear io.github.stepersjmj.kids`** — 테스트 영상이 로그인 시 드라이브 목록에 합쳐지는 것 방지

## 관례·함정
- 입력칸에 list= 가 든 주소 하나(영상 주소에 붙어 있어도) → `addPlaylistAll(listId, oneId)`: `fetchPlaylistIds` 로 받아 카테고리 이름 prompt(기본값 = oEmbed `playlist?list=` 의 title, 20자) → 그 카테고리 만들고 끝에 추가·그 탭으로(있는 건 건너뜀, 빈 이름 = 카테고리 없이), 취소·실패면 v= 영상 하나만(2026-11-12, 페파 피그 시즌1 52개 확인).
  예전엔 list 만 있는 주소 = 목록 교체 '연결' 이었으나 카테고리 덮어쓰기가 위험해 바꿈 → 연결은 `?pl=` 로만
- 유튜브 재생목록 연결(`settings.pl`, `?pl=`): API 키 없이 숨긴 보조 YT.Player(#plLoader)를
  `playerVars.list`로 만들고 `getPlaylist()`로 ID 목록을 얻음. **기존 플레이어에 cuePlaylist 재호출은
  목록이 안 바뀜** → 매번 destroy 후 새로 생성. 실패(비공개·잘못된 ID)는 15초 타임아웃으로 처리.
  129개 재생목록까지 확인됨(상한은 미확인, 예전 기준 200개 내외로 알려짐)
- localStorage 키: `home-playlist-v1`, `home-playlist-settings-v1` — 형식 바꾸면 키 버전 올릴 것. 항목은 `{id,title,bad?,start?}` — `start`(초)는 영상별 시작 시각(2026-10-27).
  PC·폰 목록 행의 ⏱(SVG `ICON.clock` 알약 `.st`, PC 제목 아래 줄은 '지금 보는 중'/ID 대신 'mp3 다운' 버튼(재생 불가면 그 문구), 설정되면 `.set` 노란 알약+시간. `openStart` → #startDlg "여기서부터 보기", '지금 위치 1:12' 라벨은 재생 중이면 0.5초마다 갱신,
  '처음부터로' = 지우기. 폰은 화면 가운데 카드. ⏱·✕ 위 mousedown 은 행 draggable 을 잠시 꺼 DnD 가 안 시작되게) 로 설정, `loadVideoById({videoId,startSeconds})` 로 재생, 미리 받기도 그 지점에서 대기.
  일시정지 때 `#btnMark`(2026-11-25, .m 안 다음 버튼 오른쪽에 absolute — 가운데 정렬 유지, 폰은 #bar 기준 영상 틀 오른쪽 아래, 캐스트 중엔 숨김. TV 도 표시(2026-11-25) — `barButtons()` 순서가 이전·재생·다음·⏱·전체화면으로 바뀌므로 생기거나 사라질 때 `paintMark` 가 포커스 있던 버튼을 따라 `barIdx` 를 다시 잡음, 포커스 링은 빨강): `paintMark()`(tickProgress·setPlayIcon 때) 가 두 모양(`dataset.mode`): 'set' 노랑 = PAUSED 이고 지금 위치 ≠ start → 지금 위치 표시, 누르면 그 초를 start 로 / 'clear' 초록 `.same` = start 가 있음(재생 중에도 늘 보임) → 저장된 시각 표시, 누르면 해제.
  동기화 서명 `listSig` 에 `@start` 가 들어가 시작 시각만 바꿔도 드라이브로 밀림(드라이브 파일·JSON 내보내기에도 start 포함). TV 골라 보기 썸네일에 ⏱ 배지
- **용어(2026-12-28)**: 화면·README 에서는 '카테고리'를 **'리스트'** 로 부른다(사용자 요청). 코드 이름(`cats`·`cat`·`catCol`·#catDlg…)과 localStorage·드라이브 파일 키는 그대로. 이 문서의 '카테고리' = 화면의 '리스트'. 새 문구는 '리스트'로 쓴다
- **같은 영상을 여러 리스트에(2026-12-30)**: 항목 하나 = (id, cat). 한 리스트 안에서는 같은 id 가 하나뿐, 리스트가 다르면 같은 id 가 또 있어도 된다(`keyOf` = id+'\n'+cat). 리스트 없는 항목은 그 영상이 어느 리스트에도 없을 때만 하나(`dedupeItems` — `normalizeCats`·`mergeLists` 가 부름).
  넣기는 전부 `addTo(id, cat, title)`(그 리스트에 있으면 false, 리스트 없던 항목은 그 리스트로 옮겨 목록 끝으로, 다른 리스트에 있으면 제목·start·rate 복사) — 입력칸·?add=·유튜브 가져오기·재생목록·JSON. **NAS 에서 가져오기만 예전처럼 id 전체로 거름**(다른 리스트로 옮겨 둔 파일을 폴더 이름 리스트에 다시 넣지 않게).
  `view()` = `viewOf(curCat())`: '전체'는 같은 id 의 맨 앞 항목 하나만(재생·TV 목록·스피커 루틴 `spkRoutinePayload` 도). `rebuildOrder` 가 보던 영상이 지금 리스트에 다른 항목으로 있으면 idx 를 그 항목으로 옮김(탭을 바꿔도 표시·다음 순서가 이어짐) → idx 를 기억해 비교하던 곳은 id 로(`listPausedId`).
  목록이 바뀐 뒤 지금 영상 찾기는 `curItem()` → `findCur(c)`(같은 객체 → 같은 (id,cat) → `findId` 지금 리스트 먼저) — `items.findIndex(x => x.id === curId)` 를 새로 쓰지 말 것(여러 리스트에 든 영상이면 엉뚱한 항목).
  고르기 창 `#catPick` 은 누를 때마다 넣고 빼기(`toggleItemCat(id, name)`, 창은 열린 채, ✓, '없음' = 모두 빼고 하나만), 탭에 끌어 놓기 `setItemCat` 은 옮김(그 리스트에 이미 있으면 거절, '전체'에 놓으면 지금 리스트에서만 뺌). 행 알약은 `음악 +1`.
  지우기 `removeItem(i)`: 리스트를 고른 채면 그 항목만, '전체'면 보이는 리스트의 같은 id 모두(숨긴 리스트는 남김). '전체'에서 순서를 바꾸면 `moveItem` 이 더 앞에 남은 같은 id 항목을 옮긴 항목 뒤로 보냄(안 그러면 줄이 예전 자리에 보임).
  start·rate·bad 는 영상에 딸린 값 → 바꿀 때 `sibs(it)` 모두에. TV 순서 바꾸기 스냅샷(`tvMoveSnap`)·`tvMoveId` 는 keyOf.
  동기화 `mergeLists`: 세 쪽(local·remote·base) 어디서든 id 가 둘 이상인 영상만 (id,cat)로, 나머지는 예전처럼 id 로 맞춤(하나뿐인 영상의 리스트 바꾸기는 '옮김'으로 합쳐짐). 드라이브 파일 형식은 그대로(같은 id 가 cat 만 달리 여러 번). 서버 hublist·google_ha 카드는 목록을 그대로 넘겨서 안 고침.
  시험(로컬, 콘솔): addTo·toggleItemCat·removeItem·mergeLists 여섯 경우·driveRead/driveWrite 가짜로 원격만 바뀜·탭 바꿀 때 idx·'전체' 순서 바꾸기·`?app=1` 순서 바꾸기 취소 확인함. 실제 드라이브·TV·허브에서는 확인 안 함.
- 리스트 숨기기(2026-12-28): `hidCats`(이름 배열, localStorage `home-playlist-cathide`, 드라이브 파일 `hidden`) · `isHid(name)` · `shownCats()` · `allCount()`('전체' 숫자) · `toggleCatHide(name)`(편집 창 #catDlg 줄의 눈 버튼 `.eye`, `ICON.eye/eyeOff`).
  효과: `view()` 의 '전체'가 숨긴 리스트 영상을 뺌(→ 재생 순서·TV 오른쪽 목록·골라 보기 전부), TV(`tvChips`)·허브엔 탭 없음, **`curCat()` 은 앱 모드(TVAPP)에서 숨긴 이름이면 ''**(TV 가 그 리스트를 보던 중 숨겨지면 전체로).
  PC·폰 `#cats` 는 숨긴 탭을 맨 뒤에 `.tab.hid`(점선·흐림·눈 가림)로 남겨 눌러서 관리(그 탭을 고른 채 넣으면 그 리스트로). 아침 루틴이 숨긴 리스트면 TV(`kidsTvRoutine`)·스피커(`spkRoutinePayload`) 모두 전체(숨긴 것 빼고), 루틴 창 선택지에 '(숨김 — 전체로 재생)'.
  동기화: `stateSig` 5번째 인자 hid(정렬해 붙임), 원격만 바뀜 = 원격 값(예전 파일엔 `hidden` 키가 없음 → 이 기기 것 유지), 둘 다 = `mergeNames`. `normalizeCats` 가 없는 이름을 버리고 `renameCat` 이 이름을 따라 바꿈.
  허브: `pushHubList` 가 숨긴 리스트와 그 영상을 빼고 보냄 → google_ha 카드는 안 고쳐도 됨(허브 화면은 `hidCats = []`).
  시험: 로컬(8765)에서 콘솔로 items·cats 를 넣고 `toggleCatHide`, `?app=1` 로 TV 화면, 동기화는 `driveRead`/`driveWrite` 를 가짜로 바꿔 네 경우(처음·원격만·예전 파일·둘 다) 확인함
- 카테고리(2026-11-10): `cats`(이름 배열, 순서 = 탭 순서, localStorage `home-playlist-cats`) + 항목 `cat`(이름 하나, 없으면 '전체'에만 — 2026-12-30 부터 같은 영상이 리스트마다 항목 하나씩 있을 수 있음, 위 절) + 기기별 `settings.cat`('' = 전체, `curCat()` 은 없는 이름이면 '').
  `view()` = 지금 카테고리에 보이는 items 인덱스 배열 — **목록 행 번호·끌기(dragFrom/dropTarget)·`moveItem(from,to)`·TV `tvSel`/`tvMove` 는 전부 view 안의 위치**, 재생·삭제·⏱(`playIndex`/`removeItem`/`openStart`)은 items 인덱스.
  `moveItem` 은 to 번째 영상 앞(위로)·뒤(아래로)에 끼워 다른 카테고리 영상의 자리는 안 건드림(전체 보기에선 예전과 동일). `rebuildOrder`/`shuffled` 도 view 기준 → 재생이 카테고리 안에서만 돎.
  새로 넣는 영상은 `catField()` 로 지금 카테고리(입력칸·?add=·유튜브 가져오기·JSON·연결 재생목록의 새 영상). UI: PC·폰 `#cats` 탭(행을 탭에 끌어 놓으면 그 카테고리), 행의 `.cg` 알약 → `#catPick`, 편집 → `#catDlg`(이름 바꾸기·손잡이 `.cgrip` 끌기 `attachCatGrip` → `moveCat(from,to)`(Pointer Events, 끄는 줄은 transform·사이 줄은 한 칸씩 비킴, 놓을 때 한 번 반영)·✕ → `deleteCat` 이 고르기 창 `askChoice(title, info, opts)`(#choiceDlg, Promise 로 key·취소 null — 유튜브 가져오기 `importSource` 의 전체/재생목록 이름 카테고리/취소 에도 씀): 카테고리만 / 영상까지 전체(빈 카테고리면 숨김, 보던 영상이 지워지면 멈춤) / 취소, Esc·바깥 = 취소).
  TV: `tvChips()` 맨 앞에 `cat:true` 칩들 → `#tvCats` 탭으로 그림(있으면 h2 '뭐 볼까?' 숨김), ◀▶ 는 칩 줄 하나로 이어짐, ● = `setCat`(keep, 안 닫힘). (앱 오른쪽 위 '골라 보기' 안내 #pickHint 는 2026-11-10 사용자 요청으로 없앰 — 카테고리 이름은 #tvSide 머리에)
  동기화: 드라이브 파일 `{updatedAt, items:[{id,title,start?,cat?}], cats, colors}`, 서명 `stateSig` = listSig(`#cat` 포함) + cats. 둘 다 바뀌면 `mergeLists`(공통 영상은 이 기기에서 안 바꾼 start/cat 만 원격 값) + `mergeNames`.
  색(2026-11-12): `CAT_COLORS`(8색) 번호를 `catCol`{이름: 번호}(localStorage `home-playlist-catcolors`)에 고정 — `normalizeCats` 가 없는 카테고리에 안 쓰인 첫 번호를 주고 없어진 건 버림(예전 사용자는 자리 순서대로 = 고정 전 색과 같음), `renameCat` 은 번호를 옮김. `catColor(name)`, `paintCat(el,name)` 이 `--cc` + `.cc` 를 붙여 CSS(color-mix 연한 배경·진한 글자, .on 이면 꽉 찬 색)가 그림. PC·폰 탭·행 `.cg` 알약·#catPick·#catDlg 점·TV `#tvCats` 탭·#tvSideTitle. '전체'·카테고리 없음은 색 없음. 드라이브 파일에 `colors` 로 동기화(stateSig 에 `이름=번호`, 원격만 바뀜 = {...로컬, ...원격}, 둘 다 = {...원격, ...로컬})
  한글 입력칸 Enter 는 `e.isComposing` 이면 무시(조합 중 Enter 로 추가하면 남은 글자가 다시 들어감)
- 영상별 재생 속도(2026-11-10): 항목 `rate`(1 이면 키 없음, `rateOf()`/`rateField()`). PC·폰 바의 `#btnRate` 칩(반복·랜덤 옆)이 **지금 영상**의 값을 `RATES` 1 → 1.25 → 1.5 → 0.75 순으로 돌림(`cycleRate`), 앱(body.app)은 칩 숨김·재생만.
  적용은 `applyRate()` 를 활성 플레이어 **PLAYING 때마다** 호출 — loadVideoById 후 1배로 돌아가고, 미리 받기 교대 후에도 새 활성의 PLAYING 에서 맞춰짐(앞 광고는 PLAYING 을 안 내서 정상 속도).
  동기화: listSig 에 `~rate`, 드라이브·JSON 에 rate, mergeLists 필드에 rate. 표시: 목록 행 썸네일 오른쪽 아래 `.thw .rt` 배지(폰 행 폭이 좁아 .sub 줄에 넣으면 mp3 버튼이 밀림), TV 격자 배지 '⏱ 0:10 · 1.5x'
- NAS 영상(2026-11-10): 항목 id `nas:폴더/파일.mp4`(`isNas`/`nasRel`/`nasUrl`) = (2026-12-28 부터) Reelsnap `/kids/media?path=…&t=토큰` 을 `<video id="nasVideo">` 로 재생 — 위 'NAS 영상 잠금' 절. 예전엔 Web Station `…/site/mjimage/kids/…` 를 바로 썼음.
  목록·썸네일은 Reelsnap(mjdownloader `server.js` 의 `/kids/list`·`/kids/thumb`, docker-compose 볼륨 `/volume1/docker/kids/kids-media:/kids:ro`, `NAS_API` = :8443, `?nas=http://127.0.0.1:3199` 로 바꿔 테스트 — 로컬 서버는
  `$env:PORT=3199; $env:KIDS_DIR='\\192.168.22.26\docker\kids\kids-media'; node server.js`). `importNas()`(#btnNas, 도구 줄 맨 앞) = 폴더 → 카테고리, 새 파일 추가 + **NAS 에 없는 nas: 항목은 목록에서 뺌**(2026-11-11, NAS 영상만 있던 카테고리가 비면 그것도, 보던 영상이 빠지면 멈춤, 목록이 통째로 비면 confirm — 취소 시 그대로). **함정**: 컨테이너는 `reelsnap` 사용자로 돌아 `/kids/list` 가 EACCES → DSM File Station 에서 kids 폴더 속성 → 권한 → Everyone 읽기(하위 폴더·파일에 적용)로 해결(2026-11-11, 재빌드 불필요).
  재생: `playIndex` 가 nas 면 `playNas`(유튜브 stopVideo + `#player-wrap.nas` 로 yt 숨김, 시작 시각은 `#t=초`), 아니면 `nasStop` 후 기존 경로. **플레이어 조작은 `ctl()`**(nasOn 이면 `VID` = 유튜브와 같은 이름의 video 래퍼) —
  진행 막대·스크럽·seekByTotal·togglePlay·applyRate·openStart 가 이걸 씀. 활성 유튜브의 onStateChange/onError 는 nasOn 이면 무시, 미리 받기는 다음이 nas 면 대기 플레이어 비움.
  video 이벤트: playing(덮개 숨김·속도·미리 받기)·ended(다음)·error(bad 표시 후 건너뜀). 썸네일 404 는 document error 캡처로 기본 그림(NAS_NOTHUMB). 목록 행은 mp3 다운 대신 'NAS'
- 도구 줄(#tools: 유튜브에서 가져오기·JSON…)·카테고리 탭(#cats)은 PC·폰 모두 **한 줄 가로 스크롤**(2026-11-29, 스크롤바 숨김, 자식 flex:none, #cats 는 위아래 3px 여백으로 .drop 링 안 잘리게, 폰은 화면 끝까지 -20px). PC 는 세로 휠을 옆으로 바꾸는 wheel 리스너(넘칠 때만)
- PC 목록 아래 단축키·북마클릿 안내(#hint, 폰은 숨김): 맨 위 `#hintToggle` '단축키 · 도움말 ^' 로 접기/펼치기(2026-11-29) — `#hint.closed` 면 머리 줄만, 상태는 기기별 `settings.hintClosed`(load() 뒤 `paintHint()`). '로그인하면 드라이브로 목록이 맞춰집니다' 안내도 여기 한 줄(2026-11-29) — 그래서 #syncStatus 는 처음 `.idle`(PC 는 숨김, 폰은 '로그인 안 함' 알약 그대로)이고 `setSyncStatus` 가 className 을 바꾸면 나타남
- v3 아이패드(2026-12-05): `TOUCHAPP` = 앱 모드(TVAPP, 흉내 포함) && (pointer:coarse || maxTouchPoints>1 — iPadOS 사파리는 데스크톱 UA) → `body.touch`·`html.touch`(바깥 띠 크림색).
  `#pickBtn`(#stage 안, #bar 밖 — barButtons 순서에 안 낌, 오른쪽 위 right 24u top 14u) = `tvShow()`, `#tvClose`(#tvChips 밖·뒤 — tvChips 순환에 안 낌) = `kidsTvBack()`. 둘 다 body.touch 에서만 보임.
  `touchUI()` 면 포커스 링(.kfocus·.sel·.tsi.kf)을 아예 안 붙임(barMark·tvRender·renderTvSide). 골라 보기 `#tvItems` 터치 스와이프(가로 60px 넘고 세로보다 클 때) → `tvGoPage(±1)`(tvSel 을 그 페이지 첫 영상으로 옮겨 tvRender 가 페이지 유지), 밀고 난 click 은 캡처로 막음, `#tvPages i` 탭 → 그 페이지.
  흉내+터치(아이패드 사파리)는 로그인 칩 없음. 전체화면 해제는 `body.touch.full #fsExit`. 3연타 삭제·● 2초 순서 바꾸기는 키 입력에서만 오므로 터치엔 원래 없음.
  함정: 820px 이하 폰 CSS 가 좁은 앱 화면에도 걸림(로고 숨김 등) — 폰 전용 `#bar { position:relative }` 는 `body:not(.app)` 로 묶어 앱의 전체화면 버튼 위치를 지킴
- v3 폰 바(≤820px): 양옆 버튼 32px·gap 4, 속도 36px, 가운데 gap 8 → 390px 에서 양옆 108px 안·재생 버튼이 화면 정중앙. v3 PC 머리(≥821px): 빈 h1 숨김, #syncStatus flex:1 로 로그인 버튼과 한 줄(로그인 전 .idle 은 숨김 → 버튼만 오른쪽)
- TV 골라 보기 카테고리 탭 `#tvCats` 도 overflow-x:auto(2026-12-05, 전엔 hidden 이라 아이패드·마우스로 못 밀었음) + 휠·`.more` 흐림 — 리모컨은 tvRender 가 고른 탭으로 scrollLeft 맞춤
- v3 #tools·#cats 가 넘치고 오른쪽에 더 있으면 `.more` → mask-image 로 오른쪽 끝 흐림(`paintMore`: scroll·resize·render 때). 목록 행 재생 불가 문구는 '재생 불가'
- 폰 입력란(#urlInput)은 글자 16px — iOS 사파리는 16px 미만 input 에 포커스하면 화면을 확대함
- 높이는 `100dvh` (iOS 사파리 100vh 는 툴바 뒤까지 포함돼 목록 마지막 줄이 가려짐). 스크롤 영역(#list, #tvItems)은 flex 자식이라 `min-height:0` 필수
- 디자인: `:root` 토큰(크림 배경 `--bg`, 빨강 `--accent`, 포커스 `--focus`…)과 글꼴 Jua(제목·칩·번호, `padding-top:2px` 로 세로 보정)·Gowun Dodum(본문).
  이전·재생·다음 버튼은 시안(v2: TV 44/56, 폰 40/52)보다 작게(사용자 요청, 2026-10-28 재확인): PC 52/68, TV 40/50(u), 폰 36/46(반복·랜덤·전체화면·새로고침 34). 진행 막대는 세 화면 모두 `시간 · 막대 · 시간`(Pretendard 600, TV 13u·폰 12px)
  TV 화면(body.app, #tvList)은 시안 960×540 기준이라 `--u: calc(100vh/540)` 단위로 치수를 적어 WebView 해상도가 달라도 비율 유지. TV 영상 틀은 680×391(테두리 10 포함 — 오른쪽 목록 넣으며 600×346 으로 줄였다가 "영상이 너무 줄어듬"으로 목록 폭을 200u 까지 줄이고 키움, 2026-11-10:
  왼쪽 열 x 24~704u 에 영상·제목·막대·버튼(위 여백 14u, 바 아래끝 527u — 더 키우면 540 을 넘음), 오른쪽 열 736~936u(200u) 에 로고·골라 보기 안내와 **#tvSide** = 지금 카테고리 목록(`renderTvSide`, render() 끝에서 TVAPP 일 때, 번호+제목만, 줄 순서는 `sideList()` = 랜덤이면 **재생 순서 order**(하단 이전·다음 썸네일과 위아래 일치, 머리에 '· 랜덤 순서', 재생 불가 영상은 안 보임) 아니면 view — 목록에서 고르면 `sidePlay` 가 랜덤일 때 orderPos 만 옮겨 다시 섞지 않음, 리모컨: 바의 전체화면 버튼에서 ▶·▲ 로 들어감(`sideEnter`, `sideSel` = view 안 위치·-1 = 바, `.tsi.kf` 노란 안쪽 링) → ▲▼ 순환·● 재생(목록에 남음, 3연타 삭제)·◀/↩ 바로 복귀(`sideKey`/`sideExit`, kidsTvBack 이 골라 보기 다음 순서로 봄)(썸네일·'다음' 표시는 사용자 요청으로 뺌), 지금 영상 가운데 스크롤))로
  높이를 직접 지정 — `aspect-ratio` 는 border-box 에 걸려 16:9 내용 영역이 안 나옴
  둥근 버튼 두께 그림자는 꼭 `inset`(바깥이면 포커스 링 안에서 처져 보임). 영상 틀 #frame(흰 테두리) 안에 #player-wrap(A/B 플레이어)
- 반복·랜덤(셔플): 세 화면 모두 아이콘 칩(🔁 `ICON.repeat`, 🔀 `ICON.shuffle`, 켜짐 .on 초록). PC 바 40px 원·폰 바 왼쪽 34px 원·TV 골라 보기 칩(숨은 #btnLoop/#btnShuffle 을 클릭). S 키 복귀.
  토스트는 #btnLoop/#btnShuffle onclick 에서 한 번만. 랜덤은 기기별 localStorage 에 저장, 반복은 `load()` 에서 시작할 때 항상 켬(2026-10-28, 끄면 그 세션만)
- PC·폰 전체화면 = `#frame.requestFullscreen()`(영상 틀만). 거부되거나 800ms 안에 응답 없거나 API 없음(아이폰 사파리) → `setFull(true)`(body.full CSS 전체화면) + #fsExit ✕ / Esc.
  Claude 앱 내장 브라우저는 요소 전체화면을 안 받아 항상 fallback 으로 떨어짐(실제 크롬·TV·폰에서는 정상 동작 확인됨, 2026-10-09)
- PC 오른쪽 목록 폭(2026-11-06): `body` grid 두 번째 열이 `clamp(380px, var(--side-w), 60vw)`, `#sideGrip`(#side 왼쪽 가장자리 10px 띠, Pointer Events 캡처, 폰·body.app 은 display:none)을 끌면 `--side-w` 갱신,
  놓을 때 `settings.sideW`(px, 기본 380 이면 키 삭제)로 저장 → `applySideW()` 가 시작 때 적용. 두 번 누르면 기본 폭. 끄는 동안 `body.resizing` 이 iframe 의 pointer-events 를 끔(유튜브 iframe 이 마우스를 먹어 pointermove 가 끊기는 것 방지)
- 목록 순서 변경: PC 는 HTML5 DnD(`.item[draggable]`, `moveItem`) — **dragover/drop 은 행이 아니라 `#list` 가 받고 `dropTarget(y, from)` 으로 자리를 계산**(행마다 받으면 행 사이 8px 틈·목록 여백에 놓았을 때
  아무 일도 안 일어남 → "순서 바꾸기가 안 된다"는 보고의 원인, 2026-11-04). 손잡이(≡) Pointer Events 끌기(`attachGrip`)는 PC·폰 공통(터치 노트북 대비), 왼쪽 스와이프 삭제(`attachSwipe`)는 폰만.
  **끄는 동안 DOM 을 옮기면(insertBefore) 포인터 캡처가 풀려 pointerup 이 안 옴** → 행은 transform 으로만 띄우고 표시선(.drop-before/after)으로 자리 표시, 손 뗄 때 `moveItem` 한 번. 리스너는 document 에 걸어 캡처와 무관하게 받음,
  행 왼쪽 스와이프 = 삭제(`attachTouch`, `.item { touch-action:pan-y }`): 행 오른쪽 바깥에 붙은 `.swipeBg`(left:100%, z-index:-1, #list overflow-x:hidden)가 드러나고
  80px 넘으면 `.willDelete`, 놓으면 `askDelete()` 확인 레이어(#confirm) → 삭제/취소. ▲▼ 버튼은 없앰
- 맨 위로(2027-01-02): 행 번호 아래 `.top`(`.nc` 세로 칸 — 옆에 두면 폰 제목 폭이 줄어서, 첫 줄엔 없음) = `moveItem(p, 0)`(지금 리스트의 맨 위). 스크롤은 그대로 두어 여러 개를 이어서 올릴 수 있음.
  끌 때 경계 자동 스크롤 = `edgeScroller(el, onScroll)`(경계 60px 안·바깥, rAF 라 손을 멈춰도 계속). 손잡이 끌기는 `attachGrip`, PC DnD 는 document 의 dragover(목록 위 탭·머리로 넘어가도 계속, 옆으로 나가면 멈춤)가 씀.
  **함정**: 끄는 행을 transform 으로 내리면 scrollHeight 가 늘어 끝없이 내려감 → 시작 때의 끝 위치(`max`)로 막음
- 진행 막대 `tickProgress` 500ms + 클릭·드래그 이동(`scrubbing` 중엔 tick 멈춤, 놓을 때 seekTo), 제목 옆 점 `renderDots`(order 기준, 25개 넘으면 숫자), TV 이전·다음 썸네일 `renderDeck`, ⏯ 아이콘은 PLAYING/BUFFERING 때 정지 모양
- 유튜브 자체 UI 숨김: `controls:0`(하단 바·설정·자막 버튼 제거) + iframe 을 위아래 `--crop`(72px)만큼 키워 틀 밖으로 밀어 마우스 올림 때 제목 줄·로고를 가림(영상은 16:9 로 가운데 맞춰져 안 잘림)
  + PAUSED 때 `showCover('일시정지', id)` 로 영상 썸네일(maxresdefault → 없으면 mqdefault) 덮개(유튜브 일시정지 추천 화면 가림). 덮개는 pointer-events:none 이라 눌러서 재개 가능.
  영상에 박힌 자막·워터마크는 못 지움
- 폰(≤820px)은 세로 한 줄: 영상 틀 → 진행 막대 → 작은 이전·재생·다음(칩 없음) → 제목·동기화 알약 → 붙여넣기 카드 → 도구 줄 → 목록. ('도구 보기' 접기 버튼은 2026-11-29 없앰 — 도구 줄이 늘 보임, 맨 앞이 #btnNas(예전 #nasRow 에서 옮김). #link 안내 줄은 ?pl= 연결이 있을 때만)
  폰은 settings.tv 가 true 여도 목록을 보여 줌. 폰 스크롤은 #side 전체(제목·카드·목록 함께, #list 는 flex:none) — 영상+버튼(#stage)만 고정
- 자막: `cc_load_policy:0` 만으로는 자동 생성 자막이 켜짐 → PLAYING 때마다 `unloadModule('captions')`(`captionsOff`). 영상에 박힌 자막은 못 지움
- 광고 음소거: 앞 광고는 덮개 아래에서 소리만 남 → loadVideoById 직전 mute(`adMute`), 본영상 PLAYING 때 unMute(`adUnmute`).
  IFrame API 엔 광고 상태가 없어 중간 광고는 못 막음. **광고는 onStateChange 를 내지 않음** → PLAYING = 본영상 시작 (아래 미리 받기도 이 가정)
- 앞 광고 안내(2026-12-24): "크롬캐스트에서 유튜브 영상이 너무 오래 걸린다" = 덮개 아래에서 도는 앞 광고(흉내 화면 측정: 첫 영상 30초, 직접 고른 영상은 광고 2개로 57초 넘게 — controls:0 이라 건너뛰기도 못 함. 페이지·플레이어 준비는 3초 안).
  광고 중엔 활성 플레이어가 `getPlayerState() === -1` 인 채 `getCurrentTime()` 만 흐름(본영상이 시작되면 0 으로 돌아감) → `paintAd()`(tickProgress 가 부름, `adSince`)가 덮개에 '제목 + 광고 중 · N초 (끝나면 바로 시작해요)', 진행 막대는 0. playIndex·PLAYING 때 `adSince = 0`.
  광고는 그때그때 달라 시험 때 안 붙을 수 있음 → 콘솔에서 `mainStarted=false; showCover(제목); player.getPlayerState=()=>-1; player.getCurrentTime=()=>12` 로 흉내. 맥에서는 launch.json 의 `kids-mac`(python3)
- 다음 영상 미리 받기(`PRELOAD`, 앱에선 기본 켜짐·`?preload=1|0`): 플레이어 A/B 두 개를 #player-wrap 에 겹쳐 두고 `player`(활성)/`spare`(대기).
  활성이 PLAYING 되면 `preloadNext()` 가 `peekNext()` 영상을 대기 쪽에 음소거로 loadVideoById → 광고 소진 → PLAYING 오면 pause+seekTo(0) (`spareState` idle→loading→ready).
  `playIndex` 에서 대상 id 가 `spareId` 와 같으면 `swapToSpare()` 로 교대(ready 면 unMute+play, loading 이면 음소거 유지하고 PLAYING 때 해제), 다르면 기존대로 활성에 load.
  대기 쪽은 `.standby`(visibility:hidden — display:none 이면 재생 안 됨) 로 숨김. 이벤트는 `e.target === player` 로 활성/대기 구분.
  목록 편집으로 순서가 바뀌면 교대 조건이 안 맞아 자동으로 기존 경로로 떨어짐. 랜덤은 켤 때 섞은 `order` 를 따라가므로 예측이 맞고, 바퀴가 끝날 때는 `peekNext()` 가 다음 바퀴를
  미리 섞어 `nextOrder` 에 두고 `step()` 이 그대로 써서 교대가 끊기지 않음(`shuffled()` 는 첫 영상이 지금 영상과 같지 않게 함). 로컬 테스트: `?preload=1&add=영상ID 영상ID`
- 프리미엄: 임베드 플레이어는 유튜브 로그인 쿠키가 있어야 광고 제거 → TV 앱(WebView)·아이폰 사파리는 불가, 사용자는 광고 감수(B안) 선택
- 끝화면 추천은 `rel=0`으로 못 막음 → ENDED 시 덮개(#cover)로 가리고 바로 다음 영상
- onError 100/101/150 = 비공개/임베드 금지 → `bad` 표시 후 건너뜀. 단 일시 오류로 멀쩡한 영상이 찍히던 문제(맥 PC, 2026-11-12) 때문에:
  같은 영상의 첫 오류는 1초 뒤 한 번 다시 load(`errRetryId`, PLAYING·playIndex 때 비움), 두 번째에 bad. 미리 받기(spare) 오류는 bad 안 찍음.
  `bad` 는 세션 한정 — `load()` 가 지움(새로고침하면 다시 시도)
- file:// 로 열면 플레이어 오류가 날 수 있음 → http(s)에서 테스트
- 폰 h1 은 "하이쮸 플레이어", PC 의 "우리 영상" 제목은 뺌(2026-11-04, h1 은 빈 채로 남아 자리만 차지)
- `.bat` 파일은 꼭 **CRLF** 로 저장 (스크립트로 고쳐 쓸 때 LF 로 쓰면 cmd 가 한글 줄을 엉뚱하게 잘라 '맂'은(는) 내부 명령이 아닙니다 같은 오류). 저장소는 `.gitattributes` 로 CRLF 체크아웃
- 커밋 메시지: 한국어 한 줄 요약
