# 8화: 일요일 테마 「年収が高い IT・BtoB」 (2026-11-29 제작, Metricool 11월 한도 20/20 소진 → draft) — 훅 숫자 종류: 연봉(직전 Sky 図鑑 = 초임·휴일)
# 출처 (2026-11-29 확인)
#  電通総研(4812, 旧ISID)
#   - 平均年間給与 11,250千円・2,492人・39.9歳・勤続10.7年 (有報 2025年12月期 提出会社) https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100XRJK.pdf
#   - 28卒: マイナビ2028 オープン・カンパニー(電通総研 Xトーク！／Online Work！, 応募締切 2027/2/9, 積極受付中) https://job.mynavi.jp/28/pc/search/corp62066/is.html
#   - 初任給 大卒 月28万円(2025年4月実績)・前払い退職金・リフレッシュ休暇(5年毎)・社内マッサージ・選考(ES・適性試験→グループ面接→個別面接2回) — マイナビ2027 募集要項(27卒) https://job.mynavi.jp/27/pc/search/corp62066/employment.html
#   - 年次有給 毎年4/1に20日(就業年数問わず全員) — 公式採用HRMOS https://hrmos.co/pages/dentsusokengroup/jobs/01_13_28
#  BIPROGY(8056, 旧日本ユニシス)
#   - 平均年間給与 8,846,208円・4,359人・46.3歳・勤続20.4年 (有報 2026年3月期 提出会社) https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100YFCP.pdf
#   - 28卒: マイナビ2028 「BIPROGYキャリアセミナー」(応募締切 2026/12/31) https://job.mynavi.jp/28/pc/search/corp159/is.html
#   - 初任給 学部卒 月28.4万円・テレワーク回数制限なし・服装スーパーカジュアル・直営保養所・選考(ES＋SPI→面接3回) — マイナビ2027 募集要項(27卒) https://job.mynavi.jp/27/pc/corpinfo/displayEmployment/index/?corpId=159&recruitingCourseId=27035687
#  テクマトリックス(3762)
#   - 平均年間給与 8,464千円・666名・38.0歳・勤続8.5年 (有報 2026年3月期 提出会社) https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100YL8T.pdf
#   - 28卒: マイナビ2028 WEB会社説明会(2028年卒以上, 受付中) https://job.mynavi.jp/28/pc/search/corp76596/is.html
#   - 初任給 大卒 月25.6万円(リモート手当6,000円込)・年間休日123日・独身寮 自己負担 月1.7万円(最長3年)・バースデー休暇・選考(ES・適性検査→個人面接) — マイナビ2027 募集要項(27卒) https://job.mynavi.jp/27/pc/corpinfo/displayEmployment/index/?corpId=76596&recruitingCourseId=27017331
#  로고: テクマトリックス = 공식 SVG(rsvg-convert). 電通総研 = apple-touch-icon이 옛 ISID 마크로 보여 삭제 → 모노그램. BIPROGY = 가로형(432x46)이라 모노그램.
OUT = "20261129_nenshu_it3"
SERIES = "今日の年収が高いIT企業3社"
THEME = "知名度は低いけど年収は大手級"
SOURCE = "出典：有価証券報告書／各社採用ページ・マイナビ"
IND_COL = {"コンサル・SI": (200, 40, 60), "金融・流通のIT": (0, 120, 200), "セキュリティ": (230, 150, 0)}

# name, industry, what, stats x4, feature, flow, hire
COMPANIES = [
    ("電通総研", "コンサル・SI", "大企業のDXを、構想づくりからシステムまで支える",
     [("平均年収", "1,125万円"), ("初任給", "月28万円"), ("有給", "毎年20日"), ("従業員", "2,492人")],
     "前払い退職金・5年ごとのリフレッシュ休暇", ["ES・適性試験", "面接3回"], "28卒 受付中"),
    ("BIPROGY", "金融・流通のIT", "銀行やお店の基幹システムを作る（旧 日本ユニシス）",
     [("平均年収", "884.6万円"), ("初任給", "月28.4万円"), ("平均勤続", "20.4年"), ("従業員", "4,359人")],
     "テレワーク回数制限なし・服装自由", ["ES・SPI", "面接3回"], "28卒 受付中"),
    ("テクマトリックス", "セキュリティ", "ネットの守りと、病院向けクラウドを届ける",
     [("平均年収", "846.4万円"), ("年間休日", "123日"), ("平均勤続", "8.5年"), ("従業員", "666人")],
     "独身寮は月1.7万円・バースデー休暇", ["ES・適性検査", "個人面接"], "28卒 受付中"),
]

from make_reel_v2 import WHITE, YEL, RED
HOOK = [("知名度は低いけど", 84, WHITE), ("平均年収 1,125万円", 108, YEL), ("学生が知らない", 92, WHITE), ("IT企業を3つ紹介", 84, RED)]
