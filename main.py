from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime # 日付の扱いのためのライブラリ

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    is_settai = bool(request.form.get("is_settai"))

    # リストの中からランダムに選ぶ
    cpu = random.choice(["rock", "scissor", "paper"])

    # 接待モード
    if is_settai:
        if hand is None:
            hand = "rock"
        loses_to = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
        cpu = loses_to[hand]
        
    is_win = False
    result = "foul"

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
        result = "draw"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
                result = "win"
            else:
                result_message = "{}の負け".format(name)
                result = "lose"
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
                result = "win"
            else:
                result_message = "{}の負け".format(name)
                result = "lose"
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
                result = "win"
            else:
                result_message = "{}の負け".format(name)
                result = "lose"
        else:
            result_message = "後出しはダメです。"
            result = "foul"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           is_win=is_win,
                           result=result,
                           name=name,
                           hand=hand,
                           cpu=cpu)




# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 占い結果(5段階)ごとのメッセージ
URANAI_MESSAGES = {
    5: "最高の一日になります！何事もうまくいくでしょう。",
    4: "良いことがありそうです。積極的に行動しましょう。",
    3: "平穏な一日です。いつも通りのペースを大切に。",
    2: "少し注意が必要な日です。忘れ物に気をつけましょう。",
    1: "今日は無理をせず、ゆっくり休むのが吉です。",
}
URANAI_ERROR_MESSAGE = "入力不備で占えませんでした"

# 剰余(0〜4)をインデックスとして占い結果を取り出すための表
URANAI_TABLE = [5, 1, 3, 2, 4]


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    # 前後の空白を除去して、空白だけの入力も未入力として扱う
    name = request.form.get("name", "").strip()
    birthday_str = request.form.get("birthday", "").strip()

    # 入力チェック(名前が未入力、生年月日が未入力・日付に変換できない場合は不備)
    birth_int = None
    if name and birthday_str:
        try:
            birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
            birth_int = int(birth_date.strftime("%Y%m%d"))
        except ValueError:
            birth_int = None

    if birth_int is None:
        # 入力不備のときは占い結果1、専用メッセージ
        return render_template('uranai_play.html',
                               is_error=True,
                               rank=1,
                               message=URANAI_ERROR_MESSAGE,
                               name=name,
                               birthday=birthday_str)

    # 現在日付 - 生年月日 の絶対値 × 名前の文字数 を5で割った余りで結果を決める
    today_int = int(datetime.now().strftime("%Y%m%d"))
    diff = abs(today_int - birth_int)
    index = (diff * len(name)) % 5
    rank = URANAI_TABLE[index]

    return render_template('uranai_play.html',
                           is_error=False,
                           rank=rank,
                           message=URANAI_MESSAGES[rank],
                           name=name,
                           birthday=birthday_str)

if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)