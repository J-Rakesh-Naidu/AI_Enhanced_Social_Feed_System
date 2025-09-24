# AI Enhanced Social Feed System

A Flask-based social media platform with AI-powered features (translation and hashtags).

## Features

- User registration and authentication
- Create and view posts
- Follow/unfollow users
- Feed with posts from followed users
- Share posts
- AI-powered translation (with fallback)
- AI-powered hashtag generation (with fallback)
- Modern, responsive UI

## Quick Start

1. Install dependencies:
```
pip install -r requirements.txt
```
2. Run the application:
```
python app.py
```
3. Open your browser at `http://localhost:5000`

## API Endpoints

- `POST /api/users` - Create user
- `POST /api/posts` - Create post
- `POST /api/follows` - Follow user
- `GET /api/feeds/{userid}?limit={limit}` - Get user feed
- `POST /api/shares` - Share post
- `GET /api/translate/{postid}?lang={lang}` - Translate post
- `GET /api/hashtags/{postid}` - Generate hashtags

# AI Enhanced Social Feed System

A Flask-based social media platform with AI-powered features inspired by Instagram and LinkedIn.

## Features

- ✅ User registration and authentication
- ✅ Create and view posts
- ✅ Follow/unfollow users
- ✅ Feed with posts from followed users
- ✅ Share posts
- ✅ AI-powered translation (mock)
- ✅ AI-powered hashtag generation (mock)
- ✅ Modern, responsive UI

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and go to: `http://localhost:5000`

### Usage

1. **Register** a new account or **Login** with existing credentials
2. **Create posts** using the text area at the top
3. **Follow other users** by entering their username in the sidebar
4. **View your feed** with posts from users you follow
5. **Use AI features** on any post:
   - 🌐 **Translate**: Click to translate post content
   - # **Hashtags**: Generate relevant hashtags
   - 📤 **Share**: Share the post to your feed

## API Endpoints

### Authentication Required
- `POST /api/users` - Create user
- `POST /api/posts` - Create post
- `POST /api/follows` - Follow user
- `GET /api/feeds/{userid}?limit={limit}` - Get user feed
- `POST /api/shares` - Share post
- `GET /api/translate/{postid}?lang={lang}` - Translate post
- `GET /api/hashtags/{postid}` - Generate hashtags
- `GET /api/users/search?username={username}` - Search users

## Project Structure

```
├── app.py                 # Main Flask application
├── models.py             # Database models (SQLAlchemy)
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   └── feed.html
└── static/               # Static assets
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## Technology Stack

- **Backend**: Flask, SQLAlchemy, SQLite
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **AI**: Mock implementations (ready for real API integration)
- **Styling**: Instagram/LinkedIn inspired design

## Future Enhancements

- Real AI API integration (Google Gemini, OpenAI, etc.)
- Real-time notifications
- Direct messaging
- Post likes/comments
- User profiles
- Image uploads
- Mobile app

## Demo

To see the system in action:

1. Start the Flask server
2. Register a user account
3. Create some posts
4. Try the AI features on posts
5. Follow another user (create multiple accounts in different browsers)

The system includes mock AI responses for immediate testing and demonstration purposes.
