# キー配列生体力学評価モデル仕様書 (Calculated Mode v0.90)

## 0. 基本方針：評価要素の完全独立分離と15モジュール化

本モデルでは、二重カウントや他指標との混同を排除し、各評価要素を物理的・生理学的に独立して評価するため、タイピングコストを以下の**15の独立した詳細モジュール**に分類して出力する。
なお、統合スコア算出に関し、各モジュールのコストの寄与率は、経験に基づいた配分である。
統合スコアは参考とし、各モジュールごとに数値を比較して、レイアウトの特性を把握するために利用することを薦める。
本モデルは、適宜、更新される。

| #   | モジュール名      | 分類             | 概要・計算対象                                                                                              |
| --- | ----------------- | ---------------- | ----------------------------------------------------------------------------------------------------------- |
| 1   | **Static**        | 静的             | 指単体の筋力（押し下げ抵抗）＋無条件打鍵基本オーバーヘッド（+5.0）                                          |
| 2   | **Move**          | 移動             | 生体力学的な関節角度変化（屈曲・伸展・外転・内転・垂直）負荷に基づく移動コスト（※Roll割引適用前の純移動値） |
| 3   | **HandSplit**     | 姿勢             | 各手の動的重心（EMA）からの指の引き裂かれ・離脱ペナルティ                                                   |
| 4   | **Tendon**        | 姿勢             | 隣接指間（小薬・薬中）のY軸高低差に伴う腱の干渉・ひっぱりペナルティ                                         |
| 5   | **Flexion**       | 姿勢             | 中指・薬指の下段打鍵時に人差し指が上段に残る無理な巻き込み屈曲ペナルティ（+8.0）                            |
| 6   | **SFB**           | 文脈(ペナルティ) | 同一指での異なるキーの直後連続打鍵ペナルティ（Bigram SFB）                                                  |
| 7   | **SFS**           | 文脈(ペナルティ) | 同一指での1〜3文字置きのスキップグラム打鍵ペナルティ（Skipgram SFS）                                        |
| 8   | **Scissor**       | 文脈(ペナルティ) | 隣接指によるホーム段を経由しない行またぎシザーペナルティ（Bigram Scissor）                                  |
| 9   | **FSS**           | 文脈(ペナルティ) | 隣接指による1〜3文字置きのスキップグラムシザーペナルティ（Skipgram FSS）                                    |
| 10  | **Redirect**      | 文脈(ペナルティ) | 同一手での連続3打鍵におけるベクトル角度の急反転（慣性ターン負荷）                                           |
| 11  | **Roll**          | 文脈(割引)       | 滑らかなアルペジオ打鍵によるMoveコスト軽減量（※マイナス値表示、上限＝Move）                                 |
| 12  | **RowJump**       | 文脈(ペナルティ) | 同一手での上段-下段の直接ジャンプペナルティ（+15.0）                                                        |
| 13  | **LSS**           | 文脈(ペナルティ) | 横方向への無理な伸ばしスキップグラムペナルティ（Skipgram LSS）                                              |
| 14  | **HandFatigue**   | 疲労             | 同一手での連続連打による非線形な手全体の連続稼働疲労                                                        |
| 15  | **FingerFatigue** | 疲労             | 直近5ストローク内における同一指の集中的・過多使用（累積酷使）疲労                                           |

---

## 1. 概要と基本設計思想

本仕様書は、キーボードの物理的形状（ハードウェア特性）と、人間の手の解剖学的・生体力学的な制約（身体特性）をモデリングし、任意の論理配列が持つ「タイピングコスト（非効率性と疲労度）」を算出するための計算ロジックを定義する。

### 1-1. 両手10指トラッキングと動的計画法 (DP)

本モデルは、直前の1打鍵だけではなく、**「10本すべての指の現在座標」**を常に記憶・追跡する。テキスト内の各文字に対し、どの手・どの指で打鍵するかの全分岐をシミュレーションし、動的計画法 (DP) によってテキスト全体でのトータルコストが最小となる最適な運指パスを計算する。

### 1-2. 欠落文字（ハイフン等）のシミュレーション

コーパスに出現する文字（例：`-`）が配列に存在しない場合、親指モディファイア（`lthumb` / `rthumb`）をホールドしながらQWERTYの `f` / `j` 位置を打鍵する特殊動作としてシミュレーションされ、動的にコストが加算される。

---

## 2. 物理形状エミュレーションと座標変換

入力となる論理配列のキー位置を、3行×10列のグリッド座標 $(X_{\text{grid}}, Y_{\text{grid}})$ と定義する。

- $X_{\text{grid}}$ : 左端 0 ～ 右端 9
- $Y_{\text{grid}}$ : 上段 0、中段（ホーム） 1、下段 2

選択された形状モードに応じて物理座標 $(X_{\text{phys}}, Y_{\text{phys}})$ を算出する。

### 2-1. ロウスタッガード (Row Staggered)

- $Y_{\text{phys}} = Y_{\text{grid}}$
- $X_{\text{phys}} = X_{\text{grid}} + \text{Offset}_{\text{row}}[Y_{\text{grid}}]$ （Offset: $-0.25, 0.00, +0.50$）

### 2-2. オーソリニア (Ortholinear) / カラムスタッガード (Column Staggered)

- Ortholinear: $X_{\text{phys}} = X_{\text{grid}}$, $Y_{\text{phys}} = Y_{\text{grid}}$
- Column Staggered: 各指の長さに合わせた縦列ごとのオフセットを適用（列ごとに $+0.25, +0.10, -0.15, 0.00, 0.00, 0.00, 0.00, -0.15, +0.10, +0.25$）。

### 2-3. 手の接近角度（Angle of Approach）の回転適用

生成された物理座標に対して、角度 $\theta$（デフォルト $15.0^\circ$）の回転座標変換（ハの字姿勢）を適用する。

- 左手（Hand 1）: 時計回り回転（$\theta$）
- 右手（Hand 0）: 反時計回り回転（$-\theta$）

---

## 3. 第1階層: Static (静的コスト)

キー単体を押し下げる際の「純粋な基礎負荷」。物理的な移動距離や段によるペナルティは含まない。

$$C_{\text{static}} = W_{\text{strength}}[Hand][f] \times \text{base\_cost\_multiplier} + \text{BaseOverhead}$$

- $\text{base\_cost\_multiplier} = 20.0$ （Static 寄与率半減）
- $\text{BaseOverhead} = 2.5$ （打鍵1回につき無条件で加算される基本オーバーヘッド）
- $W_{\text{strength}}[Hand][f]$: 各指の筋力抵抗ウェイト（左右分離）。

|      | 左小指 | 左薬指 | 左中指 | 左人差し指(外) | 左人差し指(内) | 右人差し指(内) | 右人差し指(外) | 右中指 | 右薬指 | 右小指 |
| ---- | ------ | ------ | ------ | -------------- | -------------- | -------------- | -------------- | ------ | ------ | ------ |
| 上段 | 2.0    | 1.8    | 1.3    | 1.4            | 2.0            | 2.0            | 1.4            | 1.3    | 1.8    | 2.0    |
| 中段 | 1.5    | 1.4    | 1.2    | 1.1            | 1.5            | 1.5            | 1.1            | 1.2    | 1.4    | 1.6    |
| 下段 | 2.2    | 2.0    | 1.5    | 1.3            | 1.6            | 1.6            | 1.3            | 1.5    | 2.0    | 2.2    |

別途移動コストを加算することを考慮し、上中下の差は最小限、調整項分のみにしてある。

---

## 4. 第2階層: Move (移動コスト)

指が前回打鍵したキーから今回のキーへ移動する際の、生体力学的な関節運動負荷を評価する。
単純な空間距離だけでなく、以下の 5 つの角度成分および指ごとの生理特性に基づきコストを算出する。

### 4-1. 関節角度モデルと5つの角度成分

各打鍵移動について、以下の 5 つの角度成分を推定する：

- $\Delta\theta_{\text{flex}}$: 屈曲方向の角度変化（指を手前・下段側へ曲げる動き）
- $\Delta\theta_{\text{extend}}$: 伸展方向の角度変化（指を奥・上段側へ伸ばす動き）
- $\Delta\theta_{\text{abduction}}$: 外転方向の角度変化（指を手の外側へ広げる動き）
- $\Delta\theta_{\text{adduction}}$: 内転方向の角度変化（指を手の内側へ寄せる動き）
- $\Delta\theta_{\text{vertical}}$: 上下方向の角度変化（段差移動に伴う垂直方向の変化）

#### ニュートラル位置 $Y_{\text{neutral}}$ と縦方向角度算出

各指のデフォルトホーム基準点 $Y_{\text{neutral}}$:

- 小指 (Finger 0): **0.85**
- 薬指 (Finger 1): **1.10**
- 中指 (Finger 2): **1.20**
- 人差し指 (Finger 3): **1.00**

$Y$ 座標は下段に行くほど大きくなる（0=上段, 1=ホーム段, 2=下段）ため、角度成分は以下のように近似される：

- $\Delta\theta_{\text{flex}} = \max(0, Y_{\text{curr}} - Y_{\text{neutral}}[f])$
- $\Delta\theta_{\text{extend}} = \max(0, Y_{\text{neutral}}[f] - Y_{\text{curr}})$
- $\Delta\theta_{\text{vertical}} = |Y_{\text{curr}} - Y_{\text{prev}}|$

#### 横方向角度の左右手符号規則 ($X_{\text{sign}}$)

左右の手で外転・内転が発生する $X$ 座標の変化方向が反転するため、符号フラグ $X_{\text{sign}}$ を用いる：

- **左手 (Hand 1)**: $X_{\text{sign}} = +1$ （$X$ 増加 $\rightarrow$ 外転, $X$ 減少 $\rightarrow$ 内転）
- **右手 (Hand 0)**: $X_{\text{sign}} = -1$ （$X$ 増加 $\rightarrow$ 内転, $X$ 減少 $\rightarrow$ 外転）

横方向角度の近似式（$\Delta X = X_{\text{curr}} - X_{\text{prev}}$）:

- $\Delta\theta_{\text{abduction}} = \max(0, X_{\text{sign}} \times \Delta X)$
- $\Delta\theta_{\text{adduction}} = \max(0, -X_{\text{sign}} \times \Delta X)$

### 4-2. 指ごとの生体力学特性係数

各指における関節角度運動および方向別の負荷抵抗係数 $k$、ならびに筋力ウェイト $W_{\text{strength}}$:

| 指 $f$              | 屈曲 $k_{\text{flex}}$ | 伸展 $k_{\text{extend}}$ | 外転 $k_{\text{abduction}}$ | 内転 $k_{\text{adduction}}$ | 垂直 $k_{\text{vertical}}$ | 筋力ウェイト $W_{\text{strength}}$（左 / 右） |
| ------------------- | ---------------------- | ------------------------ | --------------------------- | --------------------------- | -------------------------- | --------------------------------------------- |
| 小指 (Finger 0)     | 1.8                    | 1.8                      | 2.0                         | 1.2                         | 1.0                        | **1.90** / **2.20**                           |
| 薬指 (Finger 1)     | 1.4                    | 1.0                      | 1.8                         | 1.0                         | 1.0                        | **1.60** / **1.80**                           |
| 中指 (Finger 2)     | 1.3                    | 1.0                      | 1.4                         | 0.9                         | 1.0                        | 1.20                                          |
| 人差し指 (Finger 3) | 1.0                    | 1.4                      | 1.0                         | 0.8                         | 1.0                        | **1.10**                                      |

### 4-3. 親指（Finger 4）のフォールバックモデル

親指は他の4指と関節構造・可動軸が異なるため角度モデルから除外され、極座標系旋回運動モデルが適用される：

$$C_{\text{thumb}} = (30.0 \times \Delta r + 10.0 \times \Delta\theta) \times 40.0$$

内訳スコア（`flex`, `extend`, `abduction`, `adduction`, `vertical`）はすべて $0.0$ となる。

### 4-4. Move コスト算出式（最終形）

4指（Finger 0〜3）について、角度ベースコスト $C_{\text{angle}}(f)$ および距離補正成分 $D_{\text{approx}}$ を算出する：

$$C_{\text{angle}}(f) = k_{\text{flex}}(f) \Delta\theta_{\text{flex}} + k_{\text{extend}}(f) \Delta\theta_{\text{extend}} + k_{\text{abduction}}(f) \Delta\theta_{\text{abduction}} + k_{\text{adduction}}(f) \Delta\theta_{\text{adduction}} + k_{\text{vertical}}(f) \Delta\theta_{\text{vertical}}$$

$$D_{\text{approx}} = \sqrt{(1.3 \times \Delta X)^2 + (\Delta Y)^2}$$

最終 Move コスト $C_{\text{move}}(f)$:

$$C_{\text{move}}(f) = W_{\text{strength}}[f] \times \left(\alpha \times D_{\text{approx}} + \beta \times C_{\text{angle}}(f)\right)$$

- 重み初期値（Move 寄与率 40 倍）: $\alpha = 16.0$, $\beta = 48.0$

### 4-5. 入出力仕様と Double Tap (同一キー打鍵)

- **入力**:
  - 前回打鍵状態 $(X_{\text{grid\_prev}}, Y_{\text{grid\_prev}}, Finger_{\text{prev}}, Hand_{\text{prev}})$
  - 今回打鍵状態 $(X_{\text{grid\_curr}}, Y_{\text{grid\_curr}}, Finger_{\text{curr}}, Hand_{\text{curr}})$
- **出力**:
  - 最終移動コスト $C_{\text{move}}$
  - $C_{\text{angle}}$ の角度内訳（`flex`, `extend`, `abduction`, `adduction`, `vertical`）
- **同一キー連続打鍵 (Double Tap)**:
  直前と全く同じ物理キーを同一指・同一手で打鍵する場合、$C_{\text{move}} = 0.0$ および角度内訳すべて $0.0$ となる。

---

## 5. 第3階層: Posture (姿勢コスト)

手全体あるいは複数指の相対的な位置関係による緊張や無理な姿勢に対するコスト。動的な器用さを示すウェイト $W_{\text{dynamic}}$ （左手: 小指 1.90, 薬指 1.60 / 右手: 小指 2.20, 薬指 1.80 / 中指: 1.20, 人差し・親指: 1.00）を適用する。

### 5-1. Hand Split (動的重心と手の引き裂かれ)

各手の重心（$COM$）を指数移動平均（EMA）で追跡。他の指が重心から大きく離れている場合にペナルティが発生する。

$$P_{\text{hand\_split}} = \max(0, \text{Dist}_{\text{from\_com}} - \text{NeutralDist} - 1.2) \times 4.0 \times W_{\text{dynamic}}$$

- $\text{NeutralDist}$: 人差し指・小指: 2.25, 中指・薬指: 0.75。

### 5-2. 腱の連動 (Tendon Coupling)

隣接する指同士（小薬・薬中）のY座標の差分 $\Delta Y$ が許容値（0.5）を超える場合に非線形ペナルティを加算。

- (小指, 薬指): $\alpha = 15.0, \beta = 2.0$
- (薬指, 中指): $\alpha = 10.0, \beta = 1.0$

$$P_{\text{tendon}} = \alpha \times (\max(0, \Delta Y - 0.5))^\beta$$

### 5-3. 屈曲限界 (Bottom Row Flexion Limit)

中指または薬指が下段を打鍵する際、同一手の人差し指が上段に残っている場合、固定の追加加算値（**+8.0**）を適用する。

---

## 6. 第4階層: Sequence (文脈・配列流れコスト)

### 6-1. ペナルティ項目

- **SFB (Same Finger Bigram)**: 同一指で異なるキーを直後連続打鍵。
  $$C_{\text{sfb}} = (60.0 + 100.0 \times D_{\text{sfb}}^{1.5}) \times W_{\text{dynamic}}$$
- **SFS (Same Finger Skipgram)**: 履歴内の1〜3文字放置同一指連打。減衰係数 $0.5^{\text{diff}-1}$ および寄与度乗数 $0.35$ を適用。
  $$C_{\text{sfs}} = C_{\text{sfb\_equivalent}} \times 0.5^{\text{diff}-1} \times 0.35$$
- **Scissor (シザー Bigram)**: 隣接指による行またぎ。
  $$C_{\text{scissor}} = \Delta Y \times 24.0 \times W_{\text{dynamic}}$$
- **FSS (Full Scissor Skipgram)**: 履歴内の1〜3文字放置シザー。
  $$C_{\text{fss}} = 24.0 \times W_{\text{dynamic}} \times 0.5^{\text{diff}-1}$$
- **RowJump**: 同一手でのホーム段を経由しない直截行またぎ（上段 ↔ 下段）。
  $$C_{\text{rowjump}} = 30.0$$
- **LSS (Lateral Stretch Skipgram)**: 履歴内の横方向引き裂かれストレッチ。
  $$C_{\text{lss}} = \max(0, \text{Dist} - \text{NeutralDist} - 1.2) \times 7.5 \times W_{\text{dynamic}} \times 0.5^{\text{diff}-1}$$
- **Redirect (慣性急ターン)**: 同一手連続3打鍵でのベクトル角度 $\theta$ の急反転（上限15.0）。
  $$C_{\text{redirect}} = \min(15.0, \text{Dist}^2 \times (1 - \cos\theta) \times W_{\text{dynamic}} \times \text{Const (0.1)})$$

### 6-2. ボーナス・割引項目

- **Roll Move Discount (ロールによる移動軽減)**:
  同一手における滑らかな指のアルペジオ打鍵（指差 1 の隣接指ロール、指差 2 の1本飛びロール、および指差 3 の2本飛びロール）時、算出されたロール値を `Move` コストから減算する（上限＝当該ストロークの `Move` コスト）。

  #### 非対称性の明示（方向・左右手・指ペアの3次元非対称モデル）

  本モデルのロール評価は、物理キーボードの構造および解剖学的運動特性に基づき、以下の3つの非対称性を明確に評価・算出する：
  1. **打鍵方向による非対称性 (Inward / Outward Directional Asymmetry)**:
     - **内向き (Inward)**: 外側の指から内側の指へ向かう運動（小指 0 $\rightarrow$ 薬指 1 $\rightarrow$ 中指 2 $\rightarrow$ 人差し指 3）。解剖学的に手が自然に収縮する動作で最もスムーズ。
       $$B_{\text{base}} = \max(0, 15.0 - 2.0 \times \text{Dist})$$
     - **外向き (Outward)**: 内側の指から外側の指へ向かう運動（人差し指 3 $\rightarrow$ 中指 2 $\rightarrow$ 薬指 1 $\rightarrow$ 小指 0）。手が外側に開く運動であり、内向きより軽減量を抑える。
       $$B_{\text{base}} = \max(0, 10.0 - 2.0 \times \text{Dist})$$

  2. **左右手および Row Stagger (物理配置) による非対称性 (Hardware & Hand Asymmetry)**:
     ロウスタッガード配列の行ズレ（上段 $-0.25$ / 下段 $+0.50$）の非対称なキー配置により、左右の手で対応する斜め・段またぎアルペジオの組み合わせが非対称となる。
     - **右手 (Right Hand)**:
       - 隣接ロール: `jk`/`kj`, `kl`/`lk`, `l;`/`;l`, `ui`/`iu`, `io`/`oi`, `op`/`po`, `m,`/`,m`, `,.`/`.,`
       - 段またぎ・斜めロール: `mk`/`km`, `ji`/`ij`
       - 飛びロール: `lj`, `oj`, `;j` (2本飛び), `;i`
     - **左手 (Left Hand)**:
       - 隣接ロール: `as`/`sa`, `sd`/`ds`, `df`/`fd`, `qw`/`wq`, `we`/`ew`, `er`/`re`, `zx`/`xz`, `xc`/`cx`, `cv`/`vc`
       - 段またぎ・斜めロール: `ef`/`fe`, `dv`/`vd`
       - 飛びロール: `wf`, `ae`

  3. **指ペア別難易度・軽減率の非対称性 (Finger Pair Weight Asymmetry $W_{\text{roll\_pair}}$)**:
     指の独立性と関節可動範囲に基づき、指ペアごとに軽減率ウェイト $W_{\text{roll\_pair}}$ を掛け合わせる。
     - **中指・人差し指 (`{2, 3}`)**: **1.4倍**（人差し指・中指による打鍵は極めて容易なため大きな軽減量を適用）
     - **薬指・人差し指 (`{1, 3}`)**: **1.1倍**（1本飛びロール）
     - **薬指・中指 (`{1, 2}`)**: **1.0倍**（標準ベースライン）
     - **小指・人差し指 (`{0, 3}`)**: **0.9倍**（2本飛びロール）
     - **小指・中指 (`{0, 2}`)**: **0.8倍**（1本飛びロール）
     - **小指・薬指 (`{0, 1}`)**: **0.7倍**（小指・薬指間の腱干渉により軽減量を抑制）

  #### 最終算術式と適用条件
  - **コンボ加速**: 3打鍵以上連続ロール時:
    $$B_{\text{final}} = B_{\text{base}} \times W_{\text{roll\_pair}} \times 1.2^{\text{Combo}-1} \times 24.0$$
  - **除外条件**:
    - 手切り替え（異手遷移）＝対象外 ($0.0$)
    - 2段またぎロール（上段 ↔ 下段）＝対象外 ($0.0$)
    - 小指・薬指ペア (`{0, 1}`) の段またぎ＝対象外 ($0.0$)
  - **適用方法**:
    $$\text{roll\_discount} = \min(C_{\text{move}}, P_{\text{roll}} + P_{\text{tenodesis}})$$
    （内訳出力表示には $C_{\text{roll}} = -\text{roll\_discount}$ としてマイナス表示）

- **Shortcut Bonus (合字ボーナス)**: `ligature_penalty_factor = 0.0`。多文字キー（合字）利用による打鍵回数の自動削減を通じ、`BaseOverhead` や移動コストのスキップとして自然な形でスコアに反映される。

---

## 7. 第5階層: Fatigue (疲労蓄積コスト)

疲労蓄積コストは、**同一手の連続稼働疲労（HandFatigue）** および **同一指の集中的・過多使用疲労（FingerFatigue）** の2要素に独立分離して評価・表示する。

1. **同一手の連続打鍵疲労 (HandFatigue)**:
   同一手の連続打鍵回数 $N_{\text{same}}$ ($N_{\text{same}} > 1$) に対するストロークコスト乗数：
   $$\text{Multiplier} = 1.0 + 0.01 \times (N_{\text{same}} - 1)^{1.4}$$
   異手へ遷移した時点で $N_{\text{same}} = 1$ にリセットされる。コスト増分が $C_{\text{hand\_fatigue}}$ に独立計上される。

2. **同一指の集中的使用疲労 (FingerFatigue)**:
   直近の打鍵履歴（**5ストローク以内**）における同指の使用回数 $N_{\text{finger\_burst}}$ に応じた同指酷使ペナルティ：
   $$P_{\text{finger\_fatigue}} = (N_{\text{finger\_burst}})^{1.4} \times 5.0 \times W_{\text{dynamic}}$$
   特定の指（人差し指・中指等）に短期間で負荷が集中的に連用されることを強力にペナルティ化する。$C_{\text{finger\_fatigue}}$ に独立計上される。

---

## 8. 総合スコアおよび15要素の算術関係 (Total Cost & Score Calculation)

タイピングシミュレーション全体で算出される全15項目のコストの算術関係は以下の通り定義される。

$$
\text{Total Cost} = C_{\text{static}} + C_{\text{move}} + C_{\text{hand\_split}} + C_{\text{tendon}} + C_{\text{flexion}} + C_{\text{sfb}} + C_{\text{sfs}} + C_{\text{scissor}} + C_{\text{fss}} + C_{\text{redirect}} + C_{\text{roll}} + C_{\text{rowjump}} + C_{\text{lss}} + C_{\text{hand\_fatigue}} + C_{\text{finger\_fatigue}}
$$

※ $C_{\text{roll}}$ は移動軽減額のため負の値（$-\text{roll\_discount}$）を取り、$C_{\text{move}} + C_{\text{roll}}$ の和が正味の移動負担となる。

最終的な**「総合スコア（Score）」**は、QWERTY配列の総コストを基準値（100.0）として相対的に算出される。

$$
\text{Score} = \left( \frac{\text{Layout Total Cost}}{\text{QWERTY Total Cost}} \right) \times 100
$$

## 8. 評価モデル 定数・パラメータ一覧

本モデルで使用されている各種基礎点、ペナルティ係数、および減衰パラメータの一覧です。これらの値は、生体力学的負荷（疲労、伸展、慣性など）を定量的にシミュレートするためのベースライン（`TypingProfile` のデフォルト値）として機能します。

| パラメータ名                     | デフォルト値                                                       | 適用箇所・意味                                                                                                                                                               |
| :------------------------------- | :----------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`hold_penalty`**               | `2.0`                                                              | **Hold Cost (静的疲労)**: Shiftやレイヤー等のモディファイアキーを押し続けたまま他指を稼働させた際に、1ストロークごとに加算される等尺性収縮ペナルティ。                       |
| **`thumb_interference_penalty`** | `5.0`                                                              | **Thumb Coordination (親指協調)**: 親指を手のひら内側（C/Vキー下など）に深く折り込んだ状態で、他指（人差し指・中指）を伸ばして打鍵する際に生じる解剖学的な筋干渉ペナルティ。 |
| **`base_cost_multiplier`**       | `40.0`                                                             | **Static Cost**: 指の静的な基本配置コスト（指の強さ `finger_dynamic_weights` に乗算されるベース係数）。                                                                      |
| **`base_overhead`**              | `5.0`                                                              | **Static Cost**: 1ストロークごとの基本オーバーヘッド（合字などにより打鍵数が減るとこの分が節約される）。                                                                     |
| **`sfb_base_penalty`**           | `60.0`                                                             | **Sequence**: 同一指連続打鍵（SFB）の基礎ペナルティ（元30.0から2倍）。                                                                                                       |
| **`sfb_dist_multiplier`**        | `100.0`                                                            | **Sequence**: SFB発生時、キー間の移動距離の1.5乗に乗算される係数（元50.0から2倍）。                                                                                          |
| **`sfs_multiplier`**             | `0.35`                                                             | **Sequence**: 同一指スキップグラム（SFS）のスコア寄与度乗数（現在の0.7から50%に半減 = 35%）。                                                                                |
| **`scissor_penalty`**            | `24.0`                                                             | **Sequence**: 行またぎ（Scissor）およびその派生（FSS）における距離・段差あたりのペナルティ係数。                                                                             |
| **`row_jump_penalty`**           | `30.0`                                                             | **Sequence**: 同一手でホーム段を経由せずに上段↔下段を直接行き来する直截行またぎに対するペナルティ。                                                                          |
| **`redirect_multiplier`**        | `0.1`                                                              | **Sequence**: 慣性急ターン（Redirect）における角度・距離に乗算される係数 (`Const`)。                                                                                         |
| **`redirect_max_clamp`**         | `15.0`                                                             | **Sequence**: 慣性急ターン（Redirect）ペナルティの上限値。                                                                                                                   |
| **`roll_inward_base`**           | `15.0`                                                             | **Roll**: 内向きアルペジオにおけるロールボーナス（Move割引）の基礎値。                                                                                                       |
| **`roll_outward_base`**          | `10.0`                                                             | **Roll**: 外向きアルペジオにおけるロールボーナス（Move割引）の基礎値。                                                                                                       |
| **`roll_dist_decay`**            | `2.0`                                                              | **Roll**: キー間距離が広がるごとにロールボーナスから減衰される係数。                                                                                                         |
| **`roll_pair_weights`**          | `{2,3}:1.4, {1,3}:1.1, {1,2}:1.0, {0,3}:0.9, {0,2}:0.8, {0,1}:0.7` | **Roll**: 指ペアごとのロール容易度軽減ウェイト（人差し・中 1.4, 薬・人 1.1, 薬・中 1.0, 小・人 0.9, 小・中 0.8, 小・薬 0.7）。                                               |
| **`hand_split_multiplier`**      | `2.0`                                                              | **Sequence**: 同一手の重心（COM）から外れた過度な指の広がり（HandSplit / LSS）に対するペナルティ乗数。                                                                       |
| **`flexion_penalty`**            | `8.0`                                                              | **Static**: 中指・薬指の下段（Row 2）打鍵時に人差し指が上段（Row 0）に拘束されるような、極端な屈曲・伸展状態に対するペナルティ。                                             |
| **`tendon_threshold`**           | `0.5`                                                              | **Sequence**: 腱の連動干渉（Tendon）が発生するY座標差の閾値。                                                                                                                |
| **`ema_alpha_fast` / `slow`**    | `0.55` / `0.25`                                                    | **動的重心追従**: 手の重心（COM）位置を時間経過とともに更新するための指数移動平均の平滑化係数（短距離/長距離移動時）。                                                       |
