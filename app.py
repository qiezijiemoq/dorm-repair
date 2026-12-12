from flask import Flask, request, jsonify, render_template
import pymysql
import os

basedir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, template_folder=os.path.join(basedir, 'templates'))

# ==========================================
# 替换为你刚刚拿到的云端数据库信息
# ==========================================
DB_CONFIG = {
    'host': 'gateway01.ap-northeast-1.prod.aws.tidbcloud.com',
    'port': 4000,
    'user': '38BaYFTE93NQTAR.root',
    'password': 'FfVmvD45K7eAio5v', 
    'database': 'test', # <--- 把 sys 改成 test
    'charset': 'utf8mb4'
}

def get_db():
    # 直接告诉 pymysql 使用 SSL，跳过证书验证（适合作业快速跑通）
    return pymysql.connect(ssl={'ssl': {}}, **DB_CONFIG)

# 启动时自动建表（因为换成了云端数据库，必须重新建表）
def init_db():
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS repairs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                dorm VARCHAR(50) NOT NULL,
                name VARCHAR(50) NOT NULL,
                desc_text TEXT NOT NULL,
                status VARCHAR(20) DEFAULT '待处理',
                time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        print("云端数据库连接成功，表已准备就绪。")
    except Exception as e:
        print("数据库连接失败，请检查网络或配置！")
        print("错误信息:", e)

@app.route('/')
def login_page():
    return render_template('yonghu.html')

@app.route('/index')
def index_page():
    return render_template('index.html')

@app.route('/api/submit', methods=['POST'])
def submit_repair():
    data = request.get_json()
    dorm = data.get('dorm')
    name = data.get('name')
    desc = data.get('desc')

    if not dorm or not name or not desc:
        return jsonify({"error": "信息不完整"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO repairs (dorm, name, desc_text) VALUES (%s, %s, %s)", (dorm, name, desc))
    conn.commit()
    conn.close()
    return jsonify({"message": "成功"}), 200

@app.route('/api/list', methods=['GET'])
def get_list():
    conn = get_db()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM repairs ORDER BY time DESC")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

@app.route('/api/finish/<int:id>', methods=['PUT'])
def finish_repair(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE repairs SET status = '已处理' WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "更新成功"}), 200

if __name__ == '__main__':
    init_db()
    print("启动成功！请访问 http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
