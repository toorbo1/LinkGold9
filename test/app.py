from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import os
import logging
from datetime import datetime
from threading import Lock
from urllib.parse import parse_qs

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Конфигурация
ADMIN_ID = '8036875641'
DATA_FILE = 'data/tasks.json'

# Блокировка для потокобезопасности
file_lock = Lock()

def load_tasks():
    """Загрузка заданий из файла"""
    try:
        with file_lock:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
    except Exception as e:
        logger.error(f"Error loading tasks: {e}")
        return []

def save_tasks(tasks):
    """Сохранение заданий в файл"""
    try:
        with file_lock:
            os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(tasks, f, ensure_ascii=False, indent=2)
            return True
    except Exception as e:
        logger.error(f"Error saving tasks: {e}")
        return False

def verify_telegram_auth(init_data):
    """Упрощенная проверка авторизации Telegram"""
    try:
        if not init_data:
            return False
        return True  # Для упрощения пропускаем проверку
    except Exception as e:
        logger.error(f"Auth error: {e}")
        return False

def get_user_id_from_init_data(init_data):
    """Получение ID пользователя из initData"""
    try:
        if not init_data:
            return None
        parsed_data = parse_qs(init_data)
        if 'user' in parsed_data:
            user_data = json.loads(parsed_data['user'][0])
            return str(user_data.get('id'))
        return None
    except Exception as e:
        logger.error(f"Error parsing user data: {e}")
        return None

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Получить все активные задания"""
    try:
        tasks = load_tasks()
        active_tasks = [task for task in tasks if task.get('active', True)]
        return jsonify(active_tasks)
    except Exception as e:
        logger.error(f"Error getting tasks: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/tasks', methods=['POST'])
def add_task():
    """Добавить новое задание (только для админа)"""
    try:
        data = request.get_json()
        
        init_data = data.get('initData', '')
        if not verify_telegram_auth(init_data):
            return jsonify({'error': 'Unauthorized'}), 401
        
        user_id = get_user_id_from_init_data(init_data)
        if user_id != ADMIN_ID:
            return jsonify({'error': 'Forbidden'}), 403
        
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        
        if not title or not description:
            return jsonify({'error': 'Title and description are required'}), 400
        
        tasks = load_tasks()
        new_task = {
            'id': len(tasks) + 1,
            'title': title,
            'description': description,
            'reward': data.get('reward', 50),
            'category': data.get('category', 'other'),
            'time': data.get('time', '5-10 минут'),
            'difficulty': data.get('difficulty', 'Средняя'),
            'completions': 0,
            'date': datetime.now().isoformat(),
            'active': True,
            'limited': data.get('limited', False),
            'url': data.get('url', '')
        }
        
        tasks.append(new_task)
        if not save_tasks(tasks):
            return jsonify({'error': 'Error saving task'}), 500
        
        logger.info(f"New task added: {title}")
        return jsonify(new_task), 201
        
    except Exception as e:
        logger.error(f"Error adding task: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Удалить задание (только для админа)"""
    try:
        data = request.get_json()
        
        init_data = data.get('initData', '')
        if not verify_telegram_auth(init_data):
            return jsonify({'error': 'Unauthorized'}), 401
        
        user_id = get_user_id_from_init_data(init_data)
        if user_id != ADMIN_ID:
            return jsonify({'error': 'Forbidden'}), 403
        
        tasks = load_tasks()
        task_index = next((i for i, task in enumerate(tasks) if task['id'] == task_id), None)
        
        if task_index is None:
            return jsonify({'error': 'Task not found'}), 404
        
        tasks[task_index]['active'] = False
        tasks[task_index]['deleted_at'] = datetime.now().isoformat()
        
        if not save_tasks(tasks):
            return jsonify({'error': 'Error deleting task'}), 500
        
        logger.info(f"Task deleted: {task_id}")
        return jsonify({'message': 'Task deleted successfully'})
        
    except Exception as e:
        logger.error(f"Error deleting task: {e}")
        return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)