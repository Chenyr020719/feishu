"""
触发错误的测试脚本
"""
import requests
import time
import sys


def trigger_divide_by_zero():
    """触发除零错误"""
    print("触发除零错误...")
    try:
        response = requests.post(
            'http://localhost:5000/api/divide',
            json={'x': 10, 'y': 0}
        )
        print(f"响应: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"请求失败: {e}")


def trigger_type_error():
    """触发类型错误"""
    print("触发类型错误...")
    try:
        response = requests.get('http://localhost:5000/api/user/123')
        print(f"响应: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"请求失败: {e}")


def trigger_none_error():
    """触发 None 错误"""
    print("触发 None 错误...")
    try:
        response = requests.post(
            'http://localhost:5000/api/process',
            json={}
        )
        print(f"响应: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"请求失败: {e}")


def main():
    print("="*60)
    print("错误触发器")
    print("="*60)
    print("确保服务正在运行: python demo_service/app.py")
    print()

    if len(sys.argv) > 1:
        error_type = sys.argv[1]
        if error_type == 'divide':
            trigger_divide_by_zero()
        elif error_type == 'type':
            trigger_type_error()
        elif error_type == 'none':
            trigger_none_error()
        else:
            print(f"未知错误类型: {error_type}")
            print("可用类型: divide, type, none")
    else:
        print("触发所有错误...")
        print()

        trigger_divide_by_zero()
        time.sleep(2)

        trigger_type_error()
        time.sleep(2)

        trigger_none_error()


if __name__ == "__main__":
    main()
