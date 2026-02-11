from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>일일 재고 현황표</title>

<style>
body{
    background:#f0f0f0;
    font-family:Arial;
    text-align:center;
}

h1{ margin-top:20px; }

.board{
    position:relative;
    width:840px;
    margin:60px auto;
}

.rect-row{
    display:grid;
    grid-template-columns: repeat(7,120px);
    height:200px;
}

.rect{
    border:2px solid #555;
    background:#ddd;
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    font-weight:bold;
}

.circle{
    position:absolute;
    width:120px;
    height:120px;
    border:2px solid black;
    border-radius:50%;
    background:white;

    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    font-weight:bold;
}

/* 🔵 원 안 곡종 */
.code-blue{ color:blue; }

/* 🔴 직사각형 안 곡종 */
.code-red{ color:red; }

.qty{ font-size:22px; }
.loc{ color:green; }

textarea{
    width:80%;
    height:120px;
    margin-top:20px;
}

button{
    padding:10px 20px;
    font-size:16px;
    margin-top:10px;
}
</style>
</head>
<body>

<h1>일일 재고 현황표</h1>

<form method="post">
<p>엑셀 복사 → 붙여넣기 → 확인</p>
<textarea name="excel"></textarea><br>
<button type="submit">확인</button>
</form>

<div class="board">

<!-- 직사각형 1줄 -->
<div class="rect-row">
{% for item in rect_top %}
<div class="rect">
<div class="code-red">{{item[0]}}</div>
<div class="qty">{{item[1]}}</div>
<div class="loc">{{item[2]}}</div>
</div>
{% endfor %}
</div>

<!-- 직사각형 2줄 -->
<div class="rect-row">
{% for item in rect_bottom %}
<div class="rect">
<div class="code-red">{{item[0]}}</div>
<div class="qty">{{item[1]}}</div>
<div class="loc">{{item[2]}}</div>
</div>
{% endfor %}
</div>

<!-- 원 -->
{% for i in range(18) %}
<div class="circle"
     style="
     left:{{ (i%6)*120 + 60 }}px;
     top:{{ (i//6)*200 - 60 }}px;">

    <div class="code-blue">{{circle[i][0]}}</div>
    <div class="qty">{{circle[i][1]}}</div>
    <div class="loc">{{circle[i][2]}}</div>
</div>
{% endfor %}

</div>
</body>
</html>
"""


@app.route("/", methods=["GET","POST"])
def home():

    # 기본 빈 데이터
    circle = [["","",""] for _ in range(18)]
    rect_top = [["","",""] for _ in range(7)]
    rect_bottom = [["","",""] for _ in range(7)]

    if request.method == "POST":
        text = request.form.get("excel","")
        lines = text.strip().split("\n")

        for line in lines[1:]:  # 헤더 제외
            cols = line.split("\t")
            if len(cols) < 3:
                continue

            loc, grain, qty = cols[0], cols[1], cols[2]

            # 원 매핑
            if loc.startswith("A1"):
                idx = int(loc[-2:]) - 1
                if 0 <= idx < 6:
                    circle[idx] = [grain, qty, loc]

            elif loc.startswith("A3"):
                idx = int(loc[-2:]) - 1 + 6
                if 6 <= idx < 12:
                    circle[idx] = [grain, qty, loc]

            elif loc.startswith("A5"):
                idx = int(loc[-2:]) - 1 + 12
                if 12 <= idx < 18:
                    circle[idx] = [grain, qty, loc]

            # 직사각형 매핑
            elif loc.startswith("A2"):
                idx = int(loc[-2:]) - 1
                if 0 <= idx < 7:
                    rect_top[idx] = [grain, qty, loc]

            elif loc.startswith("A4"):
                idx = int(loc[-2:]) - 1
                if 0 <= idx < 7:
                    rect_bottom[idx] = [grain, qty, loc]

    return render_template_string(
        HTML,
        circle=circle,
        rect_top=rect_top,
        rect_bottom=rect_bottom
    )


if __name__ == "__main__":
    app.run(debug=True)