"""
演示 Web 服务 - 包含故意的 bug 用于测试 Agent
"""
from flask import Flask, jsonify, request
import logging
import os

app = Flask(__name__)

# 配置日志
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'service.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@app.route('/health', methods=['GET'])
def health():
    """健康检查接口"""
    return jsonify({"status": "ok"}), 200


@app.route('/api/divide', methods=['POST'])
def divide():
    """
    除法接口 - Bug: 没有处理除零错误
    """
    try:
        data = request.get_json()
        x = data.get('x', 0)
        y = data.get('y', 0)

        logger.info(f"Dividing {x} by {y}")

        # Bug: 没有检查 y 是否为 0
        result = x / y

        return jsonify({"result": result}), 200
    except Exception as e:
        logger.error(f"Error in divide: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/user/<user_id>', methods=['GET'])
def get_user(user_id):
    """
    获取用户信息 - Bug: 类型错误
    """
    try:
        logger.info(f"Getting user {user_id}")

        # Bug: user_id 是字符串,但直接进行数学运算
        user_score = user_id + 100

        return jsonify({
            "user_id": user_id,
            "score": user_score
        }), 200
    except Exception as e:
        logger.error(f"Error in get_user: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/process', methods=['POST'])
def process_data():
    """
    数据处理接口 - Bug: None 值处理
    """
    try:
        data = request.get_json()
        items = data.get('items')

        logger.info(f"Processing {len(items)} items")

        # Bug: items 可能是 None
        total = sum(items)

        return jsonify({"total": total}), 200
    except Exception as e:
        logger.error(f"Error in process_data: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    logger.info("Starting demo service...")
    app.run(host='0.0.0.0', port=5000, debug=True)
