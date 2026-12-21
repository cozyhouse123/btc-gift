# 비트코인 증여가액 계산기

가상자산(BTC) 증여일 전후 각 1개월 동안의 거래소 일평균가액을 평균해 증여재산가액과 예상 증여세를 계산합니다.

- 페이지: `index.html` (GitHub Pages로 공개)
- 시세 데이터: `upbit.json` — 업비트 공식 공시 일평균가액, 빗썸·코인원은 공개 API 거래대금÷거래량(KST 0~24시)으로 계산
- 매일 09:47 KST에 GitHub Actions(`.github/workflows/update.yml`)가 `scripts/update_upbit.py`를 실행해 갱신

참고용 계산입니다. 실제 신고 전에는 홈택스 값과 세무사 확인을 권합니다.

만든이 · 유니버스 코지하우스2호점
