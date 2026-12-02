# 統覧 TORAN — プロジェクトナレッジ

## 概要

国会議員・首長を8軸で独自評価するデータベースサイト。
GitHub Pages でホスティング。データは `data.js` に格納。

- URL: `https://dashiyo777-oss.github.io/politicians.html`
- 収録 777名 / 評価点あり 336名 / 未評価（裏付けなし）441名 / evidence 559件（2026.11.10時点）

> ⚠️ **最初に読むこと** — [`docs/incident-2026-09-data-integrity.md`](docs/incident-2026-09-data-integrity.md)
>
> 2026年9月、出典の創作・裏付けのない評価点・出典がリンクになっていなかった等の
> 構造的な欠陥が見つかり、evidence の3分の1を削除した。同じ失敗を繰り返さないための
> 判断基準をまとめてある。evidence を追加・修正する前に必ず目を通すこと。

---

## ファイル構成

| ファイル | 役割 |
|---------|------|
| `data.js` | 全政治家データ（POLITICIANS配列）約1.5MB |
| `politicians.html` | ランキング一覧ページ |
| `politician.html` | 議員個別カルテページ |
| `parties.html` | 政党別評価比較ページ |
| `history_ranking.html` | 歴史ランキング |
| `scripts/validate_data.py` | data.js整合性チェックスクリプト |
| `.github/workflows/validate-data.yml` | CI（PR時自動検証） |
| `generate_wikipedia_batches.py` | Wikipedia情報から一括評価生成 |
| `generate_js_data.py` | data.js生成ツール |
| `apply.py` | バッチ評価結果をdata.jsに適用 |

---

## data.js エントリ構造

```javascript
{
    id:"P001", name:"氏名", reading:"よみがな", party:"政党", role:"衆議院議員",
    chamber:"衆議院",  // または "参議院"
    district:"選挙区", status:"現職", gender:"男",  // または "女"
    age:null,
    total:63, rank:"C",
    axes:[3,3,3,3,3,3,3,3],  // 8軸 各0〜5
    stances:{tax_cut:"◎", active_fiscal:"○", ...},
    plus:"強み記述", minus:"弱み記述",
    comment:"総合コメント",
    links:{tw:"", hp:"", wiki:"", yt:""},
    flag_crime:false, flag_caution:false,
    updated:"2026.06", survey:"評価済"
}
```

### survey の種類
- `"評価済"` — 本格評価済み（794名）
- `"Wikipedia基礎評価"` — Wikipedia情報のみで仮評価（0名）
- `"情報不足"` — 評価不可（0名）

---

## スコア計算式（必須）

```python
# 8軸の合計から total を計算
axes_sum = sum(axes)  # 0〜40
total = int(axes_sum * 100 / 40)  # 0〜100

# ランク判定（generate_wikipedia_batches.py の calc_rank）
def calc_rank(total):
    if total >= 90: return "S"
    if total >= 87: return "A+"
    if total >= 83: return "A"
    if total >= 80: return "A-"
    if total >= 77: return "B+"
    if total >= 73: return "B"
    if total >= 70: return "B-"
    if total >= 67: return "C+"
    if total >= 63: return "C"
    if total >= 60: return "C-"
    return "D"
```

### 有効な total 値（axes合計→total の対応例）
- sum=25 → total=62（C-）
- sum=26 → total=65（C）
- sum=27 → total=67（C+）
- sum=28 → total=70（B-）
- sum=29 → total=72（B-）
- sum=30 → total=75（B）
- sum=32 → total=80（A-）
- sum=34 → total=85（A）
- sum=35 → total=87（A+）
- sum=36 → total=90（S）

**重要**: total=76、71等は数学的に不可能な値。CI で検出される。

---

## CI 整合性チェック

PRマージ前に自動実行（`.github/workflows/validate-data.yml`）:

1. **ファイルサイズ** — 500KB 以上
2. **JavaScript 構文** — `node --check data.js`
3. **ヘッダーコメント** — "統覧 TORAN" を含む
4. **政治家数** — 800件以上
5. **total/rank 整合性** — `scripts/validate_data.py` で検証
6. **politicians_base.json の同期** — `scripts/validate_base_sync.js` で検証
7. **問題・疑惑 evidence の出典** — `scripts/validate_evidence_sources.js` で検証
8. **議員レコードの重複** — `scripts/validate_duplicates.js` で検証

ローカル確認コマンド:
```bash
node --check data.js \
  && python3 scripts/validate_data.py \
  && node scripts/validate_base_sync.js \
  && node scripts/validate_evidence_sources.js \
  && node scripts/validate_duplicates.js
```

---

## data.js 手動更新手順

### 1. エントリを探して置換（Python）

```python
import re

data = open('data.js', encoding='utf-8').read()
pid = "P001"

# ブレース深度マッチングでエントリを取得
start = data.find(f'id:"{pid}"')
ob = data.rfind('{', 0, start)
depth = 1; i = ob + 1
while i < len(data) and depth > 0:
    if data[i] == '{': depth += 1
    elif data[i] == '}': depth -= 1
    i += 1
old_entry = data[ob:i]

# 新エントリで置換
new_entry = '{ id:"P001", ... }'
data = data.replace(old_entry, new_entry, 1)
open('data.js', 'w', encoding='utf-8').write(data)
```

### 2. 複数エントリを更新する場合
**逆順処理**が必須（文字列オフセットがずれないため）:
```python
matches = list(pattern.finditer(data))
matches.reverse()
for m in matches:
    # 後ろから順に置換
```

---

## 政党別スタンス定義（主要政党）

stances の各キーの意味:

| キー | 内容 |
|------|------|
| tax_cut | 減税・基礎控除拡大 |
| active_fiscal | 積極財政 |
| discipline | 財政規律 |
| defense | 防衛力強化 |
| econ_sec | 経済安全保障 |
| immigration | 外国人受け入れ |
| renewable | 再生可能エネルギー |
| nuclear | 原子力発電 |
| expo | 万博・大型イベント |
| ir | IR・カジノ |
| mynumber | マイナンバー推進 |
| birthrate | 少子化対策 |
| education | 教育投資 |
| regional | 地方創生 |
| china | 対中強硬路線 |
| foreign | 外交積極推進 |
| food | 食料安全保障 |
| semi | 半導体・先端産業 |

記号: `◎`=強く支持、`○`=支持、`△`=中立、`×`=反対

---

## 主要政党メモ

### 減税日本・ゆうこく連合
- **代表**: 河村たかし（P135、衆議院議員・愛知1区）
- **共同代表**: 原口一博
- 主なスタンス: 大幅減税（◎）、積極財政（◎）、マイナンバー反対（×）、外国人受け入れ慎重
- 2025年参院選後に結成された新政治グループ

---

## 国会会議録API（NDL）利用ノウハウ

### 検索動作の特性

- **NDL APIは読み仮名マッチを行う**: `speaker=漆間譲司`（漢字）で検索しても、NDLに「うるま譲司」（ひらがな）で登録されている議員のレコードがヒットする。漢字とひらがなの表記ゆれはAPIが自動吸収するため、件数比較では同一の結果が返る。
- **登録名の確認方法**: `maximumRecords=5` 程度で実データを取得し、以下フィールドで本人確認を行う:
  - `speaker` — NDLに実際に登録されている発言者名（この名前でALIASESを定義する）
  - `speakerYomi` — 読み仮名（別人との区別に有効）
  - `speakerGroup` — 所属会派（政党と一致しているか確認）
  - `nameOfHouse` — 院名（衆議院/参議院）
- **数値の異常検知**: 件数が過大・過小に見えても、`speakerGroup`・`nameOfHouse`・`nameOfMeeting` の整合性を確認してから判断する。属性が本人と一致していれば数値は正当と見なせる。

### ALIASES定義のルール（fix_speech_aliases.py・fetch_question_counts.py）

- NDL APIの `speaker` 登録名（上記確認手順で取得した値）を ALIASES に設定する
- data.js の `name` フィールドとNDL登録名が異なる場合（例: data.jsは漢字、NDLはひらがな）は両スクリプトの ALIASES を同期させること

---

## 衆議院議案DBスクレイピングのノウハウ（fetch_bill_counts.py）

### URL一意 ≠ 法案一意（継続審議問題）

- **kaiji{N}.htm**: 第N回国会で審議された全法案を列挙。継続審議中の法案（前回から持ち越し）も含む。
- **keika/{HEX}.htm**: 法案の進捗ページ。**継続審議法案は会期ごとに別URL（別HEX）が生成される**。つまり「第207回衆法第2号」が8会期にわたって審議されると、8つの異なる keika URL が存在する。
- **dedupはURLではなく法案IDで行う**: 各 keika ページの `<TITLE>衆法 第X回国会 Y 法案名</TITLE>` から `(提出回次, 議案番号)` を抽出し、このペアをキーにして重複排除する。最初に出会ったページ（初出会期のもの）のみで発議者を計上する。
- **URL-based dedup は機能しない**: 全1015件の keika URL がユニークのため、URL を set に入れても排除件数=0になる。実際、Run#2・Run#3 でこの誤りが判明（341ユニーク法案 × 平均2.88会期 = 982件の keika URL を全部カウントし、2.88倍に膨張）。

### 実装上の注意

- `processed_bill_keys: set[tuple[int, int]]` を全セッション横断で保持する
- 閣法（内閣提出法案）が衆法セクションに混入することがある。`<TITLE>閣法...`でフィルタ。TITLEパース失敗（session==0）も同様にスキップ
- 参法（meisai/）のURLには会期番号が埋め込まれているため（`m{session}10*.htm`）、URL自体は会期ごとに異なる。参法の継続審議重複については要調査

---

## ⚠️ AI評価時の頻出誤りパターン（必読）

### 経歴・出身の混同（最多発）

| 間違いやすい表現 | 正しい区別 |
|---------------|-----------|
| 「○○省出身」「○○省官僚出身」 | 官僚（キャリア公務員）として省庁に入省した場合のみ使用 |
| 「経産省出身」 | 経産大臣・政務官・副大臣は**政治任命職**。省出身ではない |
| 「元○○官僚」 | 民間企業・国際機関出身者を官僚と混同しない |

**実例（過去の誤記）：**
- 田嶋要（P244）：経済産業大臣**政務官**（政治任命）→ 誤って「経産省出身官僚」と記述
- 遠藤敬（P081）：他人（木村弥生・前江東区長）の有罪判決を誤帰属

### チェックルール
- `plus` / `comment` に「○○省出身」「○○官僚」を書く場合 → Wikipedia・公式サイトで**入省経歴を必ず確認**
- 「大臣」「副大臣」「政務官」は省出身の証拠にならない
- NTT・商社・銀行・国際機関出身者は官僚ではない

### ⚠️ 議員レコードの重複防止（2026.09.22追記）

**同一人物を複数レコードに登録してはならない。** CI（`scripts/validate_duplicates.js`）で強制する。

**なぜ必要か:**
2026年9月の全件検証で、同一人物が「平仮名表記」と「漢字表記」で別レコードになっている重複が**9組**見つかった。森まさこ／三好雅子、吉良よし子／吉良佳子、福島みずほ／福島瑞穂、塩村あやか／塩村文夏など。議員総数が790人と過大に集計され、**CSVを二次利用した方にも重複レコードが届いていた**（実数は781人）。

出どころは、氏名が角かっこ付きで取り込まれた参議院議員43人のバッチとみられる（wikiリンクに `[釜萢敏]` のような表記が残っていた）。

**ルール:**
- **正式表記は参議院・衆議院の議員名簿での登録名**を採用する。通称使用を届け出ている議員は通称が登録名（例：森まさこ、吉良よし子、こやり隆史）
- **本名・戸籍名が異なる場合は `comment` に記載**する。別レコードを作ってはならない
- 氏名やリンクに角かっこ `[...]` を残さない（取り込み時のプレースホルダ）
- 読みが同じでも別人の場合がある（例：伊藤孝江／伊藤孝恵）。選挙区・経歴で判別すること

**統合の手順:**
1. 参議院・衆議院の公式名簿で登録名を確認
2. 登録名側のレコードを残し、もう一方を削除
3. 内容は具体的で検証可能なほうを採用。評価が食い違う場合は中立値から再出発
4. evidence の `pid` を生存レコードに付け替え、重複 evidence は削除
5. `politicians_base.json` と `data_core.js` からも削除する
6. `scripts/common_aliases.py` に削除した側の ID のキーがあれば、生存レコードの ID に付け替える

   2026年9月の統合では6が漏れ、吉良よし子・塩村あやか・こやり隆史・牧野たかお・森ゆうこの
   5人の表記ゆれ対応が削除済みの ID を指したままだった。発言数・主意書・議員立法の取得で、
   登録名で見つかった記録が削除済みの ID に入り、生存レコードの数字が更新されなくなる
   （2026-12-02に発見・修正）。

---

### ⚠️ 問題・疑惑 evidence の出典必須ルール（2026.09.22追記）

**`cat:"問題・疑惑"` の evidence には一次情報の `url` が必須。** CI（`scripts/validate_evidence_sources.js`）で強制する。

**なぜ必須か:**
2026年9月、note読者からの指摘を端緒に不祥事フラグの全件照合を行ったところ、自民党の公式リスト（2024年2月13日公表の不記載議員85人 / 2024年4月4日の党紀委員会処分39人）のいずれにも該当しない**41人に「不記載」「役職停止処分」が誤って記載されていた**。うち28人は axes が `[3,3,3,3,2,3,3,2]`（55/D）で完全に一致しており、バッチ評価によるテンプレート量産が原因と判明した。

削除した虚偽 evidence の**共通点は `url:""`** だった。`src` には「自由民主党党紀委員会処分決定公報」等のもっともらしい公的文書名が書かれていたが、**URLが無い＝誰も一次情報に当たっていない**。実在の政治家に対する事実無根の不祥事記載は最も重い種類の誤りであり、この構造を機械的に止める。

**ルール:**
- `src` に公的文書名を書くだけでは裏取りにならない。**必ず実際に到達できるURLを付ける**
- 検索結果ページ（`google.com/search?q=...`）は出典として認めない
- URLを用意できないなら、**その evidence は追加しない**。裏取りできない疑惑は載せない
- Wikipedia は二次情報。警告は出るがCIは通る。報道・公的資料への差し替えが望ましい

**既存の未裏取りエントリ（48件）:**
`scripts/evidence_source_baseline.json` に「既知の負債」として登録済み。このファイルは**縮む方向にしか更新できない**:
```bash
# 裏取りしてURLを付けたあと、baseline から外す
node scripts/validate_evidence_sources.js --prune
```
**このファイルに手作業でIDを追加してはならない。** 新規エントリを通すために baseline に足すのは、このルールの趣旨に真っ向から反する。

---

### ⚠️ 「団体との接点」evidence の書き方（2026.11.05追記）

政治家と宗教団体・政治団体・業界団体などとの接点は、`cat:"団体との接点"` に記録する。
**「問題・疑惑」には入れない。** 会合への出席や祝電は、それだけでは不祥事ではないため。

**ルール:**
- 出典の `url` と、接点があった時期の `date` は必須（CI `scripts/validate_evidence_sources.js` で強制）
- 何をしたのか（出席・あいさつ・講演・会費の支出・選挙支援など）を、出典の分類どおりに書く。「関係が深い」「癒着」のような評価語で要約しない
- 自己申告の調査結果など、出典の性質と時点を書き、「現在の関係の有無や政策への影響を示すものではない」ことを明記する
- 他の議員の国会での指摘や SNS の投稿だけを根拠にしない。指摘された議員ごとに、党の公表資料・本人の説明・報道など別の出典で確かめる
- 評価点（axes）には反映しない

最初の5件（E0871〜E0875）は、自民党が2022年9月8日に公表した旧統一教会との接点の調査結果。
党の会見録（https://www.jimin.jp/news/press/204166.html）には氏名一覧が載っていないため、
同日にテレビ朝日が掲載した氏名一覧を出典にしている。

---

### ⚠️ 「実績」evidence の書き方（2026.09.22追記）

2026年9月の全件検証で、「実績」evidence 101件を削除した。削除した記載には
はっきりした共通パターンがあり、いずれもCIで検出するようにしている。

**1. 出典名を創作しない**

削除した記載の多くは、以下のような名称を出典に掲げていた。**いずれも検索しても
実在しない。** 官公庁の刊行物らしい名前を組み立てただけのものである。

```
✗ 国土交通省 政策実績アーカイブ      ✗ デジタル庁政策成果報告書
✗ 内閣府政策実績資料                 ✗ 復興庁 政策実績白書
✗ 環境省政策発表・閣僚活動記録       ✗ 法務省職務報告資料
```

実在する資料名とURLを書くこと。閣僚・政務三役の在任時期であれば、
首相官邸の内閣別名簿（`kantei.go.jp`）、内閣府大臣ページ（`cao.go.jp/minister/`）、
衆参の議員プロフィールが一次情報として使える。

**2. 資料体の名前だけでは出典にならない**

`src:"参議院会議録"` とだけ書かれた40件を削除した。どの会期の、どの委員会の、
いつの会議録なのかが特定できなければ読者は検証できない。会議録を引くなら
国会会議録検索システム（https://kokkai.ndl.go.jp/）の該当ページのURLを付ける。

**3. 「〜を統括」「〜の調整」は実績ではない**

```
✗ 経済財政担当大臣として政策調整を統括
✗ 地域インフラ整備や防災対策の調整
✗ 省庁間調整を行い政策の円滑な実施を推進
```

これらは検証可能な命題を含んでいないため、正しいとも誤りとも言えない。
**法案名・予算額・日付・閣議決定名のいずれかがなければ書かない。**

**4. 役職と在任時期は必ず照合する**

役職名だけ見ると妥当に見えても、時期を照合すると破綻している例が多かった。

- 記載された役職に**就任した事実がない**（16件）
- 役職は実在するが**在任時期が記載と一致しない**（4件）— 記載の日付時点では
  別の役職に就いていた、あるいはまだ当選していなかった
- 記載された政策が**その役職の所管外**（19件）
- 在任**後**の出来事を実績としている — ラピダス設立は梶山弘志の退任10か月後、
  3か年緊急対策の完了は石井啓一の退任1年半後

**4-2. 検出パターンは末尾一致で書かない（2026.09.22追記）**

`/政策実績白書$/` のように末尾一致で書いていたため、「復興庁 政策実績白書資料」の
ように語尾を1語足しただけの出典がCIを素通りしていた。**部分一致で書くこと。**

首長20件が使っていた「◯◯県庁実績」「◯◯県庁政策実績」も同じ構造である。
県庁が「実績」という名の刊行物を出しているわけではない。出典に自治体名を書くなら、
その自治体が実際に公開している計画名・報道発表・会見録のURLを指定する。

**4-3. evidence を持たない議員に評価点を付けない（2026.09.22追記）**

裏付けとなる evidence を1件も持たない議員には、総合スコア・ランク・8軸評価を
付けない。`total:null, rank:"", axes:null, survey:"未評価"` とし、サイト上は
「評価なし（裏付け資料の確認中）」と表示する。

2026年9月時点で、評価点だけがあって evidence を持たない議員は445人（全781人の
57%）いた。**評価点は8軸の合計から機械的に算出されるため、軸に裏付けが無ければ
評価点にも裏付けが無い。** 軸だけ残して総合点を消す、という中途半端な状態を作らない。

`scripts/validate_evidence_sources.js` が以下の2方向を検出する。
- evidence が無いのに評価点がある
- evidence があるのに評価点がブランク

**4-4. 出典URLの生存確認（2026.09.22追記）**

官公庁のページは改組・年度切り替え・サイトリニューアルで頻繁に消える。
`scripts/check_evidence_urls.js` が週次（GitHub Actions）で全URLの生存を確認し、
`evidence_url_status.js` に「最後に到達できた日（last_ok）」を記録する。

2回連続で到達できなかったURLは `dead` と判定され、詳細ページに
「⚠ リンク切れ（YYYY-MM-DD 時点では閲覧可）」と保存版への導線が出る。
1回の失敗で断定しないのは、メンテナンスや一時的な障害と区別するため。

**リンクが切れたというだけで evidence を削除しないこと。**

```
1. 移転先を探す（サイト内検索・site: 検索・省庁の新着一覧）
2. 見つかれば url を差し替える
3. 見つからなければ Internet Archive の保存版を url に入れる
4. どうしても見つからない場合のみ、記述の真偽を改めて検証する
```

**URLが消えたことは、記述が誤りだったことを意味しない。** last_ok に到達できていた
記録が残っている限り、その時点で裏付けが存在したことは事実である。逆に、
一度も到達を確認できていないURL（last_ok が null）は、最初から実在しなかった
可能性を疑うこと。

手元で動かす場合:

```bash
node scripts/check_evidence_urls.js --self-test   # 判定ロジックの検証（ネット不要）
node scripts/check_evidence_urls.js --limit 20    # 先頭20件だけ確認
node scripts/check_evidence_urls.js --dry-run     # 記録ファイルを書き換えない
```

**5. 地方自治体の長としての実績を国会議員の実績欄に書かない**

知事時代の業績を主語をぼかして国会議員の実績として書くと、読者を誤認させる。
主体と時期を明示するか、国政での役職に基づく記述に差し替えること。

---

### data_core.js の同期ルール（2026.09.22追記）

**議員一覧ページ（politicians.html）は `data.js` ではなく `data_core.js` を読む。**
`data.js` だけ直しても一覧ページには反映されない。2026年9月の evidence 101件削除では
これを忘れ、一覧の「根拠」件数が830件（実際は552件）のまま表示されていた。

`data.js` を更新したら、必ず `data_core.js` と `politicians_base.json` にも
同じ変更を反映すること。`scripts/validate_core_sync.js` がCIで両者の一致を検証する。

---

### データ不整合の修正ルール（2026.07.05追記）

**一括推定修正の禁止**:
- AI推定によるパターン一致での一括修正は行わない
- AI生成データをAI推定で上書きすると誤りが検出不能になる（2026.07: role/chamber 15件誤記はこの構造で発生）
- 修正は必ず**1件ずつ**、衆参公式名簿等の一次情報で検証してから行う

**一次情報の優先順位**:
1. 参議院公式（sangiin.go.jp）/ 衆議院公式（shugiin.go.jp）の議員名簿
2. 各議員の政党公式ページ
3. Wikipedia（二次情報、補完用）

**自動検知**: `scripts/validate_chamber.py` を月次 GitHub Actions（`.github/workflows/validate-chamber.yml`）で実行し、衆参名簿との乖離を検出する。

---

## よくある作業

### 新規評価追加（Excelデータ受け取り時）

1. Excelをアップロード → Python でパース
2. 8軸スコアを設定（各0〜5）
3. `total = int(sum(axes) * 100 / 40)` を計算
4. `rank = calc_rank(total)` を設定
5. plus / minus / comment を記述
6. stances を政党傾向に合わせて設定
7. `scripts/validate_data.py` で整合性確認
8. コミット・プッシュ → PR → CI pass → マージ

### 不整合を一括修正する場合

```bash
python3 /tmp/fix_data.py  # 過去に使用したスクリプト（/tmp に保存）
python3 scripts/validate_data.py  # 確認
```

### データ更新日の表示

`politicians.html` の JS が POLITICIANS 配列の `updated` フィールド最大値を自動取得して表示。
エントリの `updated:"2026.06"` を更新するだけで反映される。

---

## ⚠️ changelog.js 必須更新ルール

**data.js を変更したら、必ず同じ PR で `changelog.js` も更新すること。**
CI がこれを自動検出して失敗させる（data.js 変更時に changelog.js 未更新は ❌ でブロック）。

### changelog.js の書き方

```javascript
// changelog.js の先頭に追記（新しいものを上に）
const SITE_CHANGELOG = [
  {
    date: "2026.06.14",          // 更新日（YYYY.MM.DD）
    label: "変更の種類を一言で",   // 例: "評価追加", "バグ修正", "機能追加"
    entries: [
      "変更内容を箇条書きで（何件追加・何を修正など）",
      "複数行OK",
    ]
  },
  // ... 既存のエントリ
];
```

### 更新例

| 作業内容 | changelog に書くこと |
|---------|-------------------|
| 評価済み人数が増えた | "評価済みXX名に到達" |
| 特定議員のデータ修正 | "XX（氏名）の◯◯を修正" |
| 情報不足→Wikipedia基礎評価 | "情報不足X件にWikipedia基礎評価を適用" |
| スタンス・コメント更新 | "XX名のスタンス・コメントを更新" |

---

## Git 運用

- 開発ブランチ: `claude/amazing-volta-Ii6eP`
- マージ方法: squash merge
- stop-hook エラー時:
  ```bash
  git config user.email "noreply@anthropic.com"
  git config user.name "Claude"
  git fetch origin main
  git rebase --exec "git commit --amend --no-edit --reset-author" origin/main
  ```

---

## 残タスク（2026.06.15時点）

### 機能系
- [ ] 更新告知自動化（GitHub Actions + X API 連携）

### 完了済み
- ✅ `Wikipedia基礎評価` 全91件の本格評価 → 0件（2026.06.14）
- ✅ `[ ]` 付き43件（参議院）の正式名称・政党確定（2026.06.14）
- ✅ `情報不足` 全件解消 → 0件（2026.06.14）
- ✅ Google Search Console 登録（2026.06.14）
- ✅ サイトマップ（sitemap.xml）作成（2026.06.14）
- ✅ 政党別レーダーチャート（院別・男女別比較）（2026.06.14）
- ✅ 議員カルテ：立法活動・採決記録リンク（2026.06.14）

---

## アクセス改善（実施済み）

- ✅ OGPタグ（politicians.html・politician.html）
- ✅ Xシェアボタン（議員カルテページ）
- ✅ title タグ動的最適化（議員名・ランク・点数を含む）
- ✅ 政党別比較ページ（parties.html）
- ✅ データ更新日表示
