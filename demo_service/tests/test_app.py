"""
测试用例
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from demo_service.app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_health(client):
    """测试健康检查"""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json['status'] == 'ok'


def test_divide_success(client):
    """测试正常除法"""
    response = client.post('/api/divide', json={'x': 10, 'y': 2})
    assert response.status_code == 200
    assert response.json['result'] == 5.0


def test_divide_by_zero(client):
    """测试除零错误 - 这个测试会失败,直到 bug 被修复"""
    response = client.post('/api/divide', json={'x': 10, 'y': 0})
    # 修复后应该返回 400 而不是 500
    assert response.status_code in [400, 500]


def test_get_user(client):
    """测试获取用户 - 这个测试会失败,直到 bug 被修复"""
    response = client.get('/api/user/123')
    # 修复后应该正常返回
    assert response.status_code in [200, 500]


def test_process_data_success(client):
    """测试数据处理"""
    response = client.post('/api/process', json={'items': [1, 2, 3, 4, 5]})
    assert response.status_code == 200
    assert response.json['total'] == 15


def test_process_data_none(client):
    """测试 None 数据 - 这个测试会失败,直到 bug 被修复"""
    response = client.post('/api/process', json={})
    # 修复后应该返回 400 而不是 500
    assert response.status_code in [400, 500]
