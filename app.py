from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from ai_services import translate_text, generate_hashtags

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///social_feed.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref=db.backref('posts', lazy=True))

class Follow(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    follower_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    followed_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('feed.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect(url_for('index'))
        return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        user = User(username=username, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

# API Endpoints
@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    user = User(username=data['username'], email=data['email'], password=data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'id': user.id, 'username': user.username})

@app.route('/api/posts', methods=['POST'])
def create_post():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    post = Post(content=data['content'], user_id=session['user_id'])
    db.session.add(post)
    db.session.commit()
    return jsonify({'id': post.id, 'content': post.content, 'created_at': post.created_at.isoformat()})

@app.route('/api/follows', methods=['POST'])
def follow_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    follow = Follow(follower_id=session['user_id'], followed_id=data['followed_id'])
    db.session.add(follow)
    db.session.commit()
    return jsonify({'message': 'Followed successfully'})

@app.route('/api/feeds/<int:user_id>')
def get_feed(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    limit = request.args.get('limit', 10, type=int)
    # Get posts from followed users
    followed_ids = [f.followed_id for f in Follow.query.filter_by(follower_id=user_id).all()]
    followed_ids.append(user_id)  # Include own posts
    posts = Post.query.filter(Post.user_id.in_(followed_ids)).order_by(Post.created_at.desc()).limit(limit).all()
    return jsonify([{
        'id': p.id,
        'content': p.content,
        'username': p.user.username,
        'created_at': p.created_at.isoformat()
    } for p in posts])

@app.route('/api/shares', methods=['POST'])
def share_post():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    # For simplicity, sharing creates a new post with shared content
    original_post = Post.query.get(data['post_id'])
    if not original_post:
        return jsonify({'error': 'Post not found'}), 404
    shared_content = f"Compartido: {original_post.content}"
    post = Post(content=shared_content, user_id=session['user_id'])
    db.session.add(post)
    db.session.commit()
    return jsonify({'id': post.id, 'content': post.content})

@app.route('/api/translate/<int:post_id>')
def translate_post(post_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    lang = request.args.get('lang', 'es')
    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    translated = translate_text(post.content, lang)
    return jsonify({'translated': translated})

@app.route('/api/hashtags/<int:post_id>')
def get_hashtags(post_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    hashtags = generate_hashtags(post.content)
    return jsonify({'hashtags': hashtags})

@app.route('/api/users/search')
def search_users():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    username = request.args.get('username')
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'id': user.id, 'username': user.username})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from ai_services import translate_text, generate_hashtags

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///social_feed.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref=db.backref('posts', lazy=True))

class Follow(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    follower_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    followed_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('feed.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect(url_for('index'))
        return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        user = User(username=username, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

# API Endpoints
@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    user = User(username=data['username'], email=data['email'], password=data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'id': user.id, 'username': user.username})

@app.route('/api/posts', methods=['POST'])
def create_post():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    post = Post(content=data['content'], user_id=session['user_id'])
    db.session.add(post)
    db.session.commit()
    return jsonify({'id': post.id, 'content': post.content, 'created_at': post.created_at.isoformat()})

@app.route('/api/follows', methods=['POST'])
def follow_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    follow = Follow(follower_id=session['user_id'], followed_id=data['followed_id'])
    db.session.add(follow)
    db.session.commit()
    return jsonify({'message': 'Followed successfully'})

@app.route('/api/feeds/<int:user_id>')
def get_feed(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    limit = request.args.get('limit', 10, type=int)
    # Get posts from followed users
    followed_ids = [f.followed_id for f in Follow.query.filter_by(follower_id=user_id).all()]
    followed_ids.append(user_id)  # Include own posts
    posts = Post.query.filter(Post.user_id.in_(followed_ids)).order_by(Post.created_at.desc()).limit(limit).all()
    return jsonify([{
        'id': p.id,
        'content': p.content,
        'username': p.user.username,
        'created_at': p.created_at.isoformat()
    } for p in posts])

@app.route('/api/shares', methods=['POST'])
def share_post():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    # For simplicity, sharing creates a new post with shared content
    original_post = Post.query.get(data['post_id'])
    if not original_post:
        return jsonify({'error': 'Post not found'}), 404
    shared_content = f"Compartido: {original_post.content}"
    post = Post(content=shared_content, user_id=session['user_id'])
    db.session.add(post)
    db.session.commit()
    return jsonify({'id': post.id, 'content': post.content})

@app.route('/api/translate/<int:post_id>')
def translate_post(post_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    lang = request.args.get('lang', 'es')
    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    translated = translate_text(post.content, lang)
    return jsonify({'translated': translated})

    

@app.route('/api/hashtags/<int:post_id>')
def get_hashtags(post_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    hashtags = generate_hashtags(post.content)
    return jsonify({'hashtags': hashtags})

@app.route('/api/users/search')
def search_users():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    username = request.args.get('username')
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'id': user.id, 'username': user.username})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
