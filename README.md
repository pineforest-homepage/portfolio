# 포트폴리오 사이트

사이트: https://pineforest-homepage.github.io/portfolio/
`main` 브랜치에 올리면(push) 1~2분 뒤 사이트에 반영됩니다 (GitHub Pages).

## 파일
- `index.html` — 사이트 전체 (문구·스타일·스크립트 모두 여기)
- `img/` — 이미지, `img/ai/cut-edit.mp4` = AI 섹션 컷·색·소리 보정 반복 영상
- `tools/make_cut_anim.py` — 위 영상을 만든 스크립트 (회사 PC 원본 경로 기준, 참고용)

## 다른 컴퓨터(집)에서 이어서 작업하기
1. Git 설치: https://git-scm.com/download/win
2. 처음 한 번 받기
   ```
   git clone https://github.com/pineforest-homepage/portfolio.git
   ```
3. 작업 전에 항상 최신으로 받기 (회사에서 고친 것 가져오기)
   ```
   git pull
   ```
4. 고친 뒤 올리기 (처음엔 깃허브 로그인 창이 뜸)
   ```
   git add -A
   git commit -m "수정 내용"
   git push
   ```
Claude Code에서는 "포트폴리오 폴더 열고 OO 고쳐서 올려줘"라고 하면 됩니다.
작업 전 `git pull`, 끝나면 `git push` — 이것만 지키면 회사·집이 꼬이지 않습니다.
