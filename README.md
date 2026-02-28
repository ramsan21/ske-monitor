# 💬 Python Chat Application

A simple, elegant web-based chat application built with Flask and vanilla HTML/CSS. No JavaScript framework dependencies required!

## Features

- ✨ Clean and modern user interface
- 📱 Responsive design (works on desktop and mobile)
- 💾 Persistent message storage (JSON-based)
- ⏰ Timestamp for each message
- 🗑️ Clear all messages option
- 🚀 Lightweight and fast
- 🔒 XSS protection built-in

## Project Structure

```
chat-app/
├── app.py                 # Flask backend
├── requirements.txt       # Python dependencies
├── messages.json         # Messages storage (auto-created)
├── templates/
│   └── index.html        # Chat UI
└── static/
    └── style.css         # Styling
```

## Installation & Setup

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or manually install:
```bash
pip install Flask==2.3.3
```

### Step 2: Run the Application

```bash
python app.py
```

You should see:
```
Starting Chat Application...
Open your browser and go to: http://localhost:5000
```

### Step 3: Open in Browser

Navigate to: `http://localhost:5000`

## Usage

1. **Type a Message**: Click in the input field and type your message
2. **Send**: Click the "Send" button or press Enter
3. **View History**: All messages are automatically displayed with timestamps
4. **Clear Chat**: Click "Clear Chat" button to delete all messages
5. **Stop Server**: Press `Ctrl+C` in the terminal to stop the application

## How It Works

### Backend (Flask)
- `GET /` - Returns the chat page
- `GET /api/messages` - Retrieves all stored messages
- `POST /api/send` - Saves a new message
- `DELETE /api/clear` - Clears all messages

### Frontend (HTML/CSS + Minimal JavaScript)
- Messages are fetched on page load
- New messages are sent via fetch API
- Auto-scrolls to latest message
- Responsive grid layout
- Smooth animations

### Storage
- Messages are stored in `messages.json`
- Auto-created on first message
- Human-readable JSON format
- Can be manually edited or deleted

## Customization

### Change Port
Edit `app.py`, line 48:
```python
app.run(debug=True, host='localhost', port=5000)  # Change 5000 to desired port
```

### Change Colors
Edit `static/style.css`:
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);  /* Change gradient colors */
```

### Change Welcome Message
Edit `templates/index.html`, around line 24:
```html
<p>Welcome to the Chat Application!</p>
<p>Start typing your messages below.</p>
```

## Troubleshooting

**Port already in use:**
```bash
python app.py  # Will automatically use port 5000
# If 5000 is taken, change the port number in app.py
```

**Module not found error:**
```bash
pip install -r requirements.txt
```

**Page not loading:**
- Make sure Flask is running (check terminal output)
- Refresh the browser page
- Try clearing browser cache

## Technical Stack

- **Backend**: Python 3 + Flask
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript (no frameworks)
- **Storage**: JSON file system
- **Server**: Flask development server

## Performance

- Lightweight: < 1MB total size
- Fast message delivery
- Efficient JSON storage
- Smooth animations
- Mobile-optimized

## Security Features

- XSS protection (HTML escaping)
- CSRF protection ready
- Input validation
- No external CDN dependencies
- Safe from injection attacks

## Future Enhancement Ideas

- Add message search
- Add dark mode
- Add emoji support
- Export chat history
- Add typing indicators
- Add user profiles
- Database integration (SQLite/PostgreSQL)
- Multi-user chat

## License

Free to use and modify for personal projects.

## Support

If you encounter any issues:
1. Check the terminal output for error messages
2. Ensure all files are in the correct folders
3. Make sure port 5000 is available
4. Try reinstalling dependencies with `pip install -r requirements.txt --upgrade`

Enjoy your chat application! 💬
