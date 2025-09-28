from nicegui import ui
import json
import os
from werkzeug.security import generate_password_hash, check_password_hash
import markdown

# Initialize data files
def initialize_accounts():
    if not os.path.exists('accounts.json'):
        with open('accounts.json', 'w') as f:
            json.dump({}, f)
    else:
        # Check if the file is properly formatted
        try:
            with open('accounts.json', 'r') as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    # Reset the file if it's not a dictionary
                    with open('accounts.json', 'w') as f:
                        json.dump({}, f)
        except:
            # If there's any error reading the file, reset it
            with open('accounts.json', 'w') as f:
                json.dump({}, f)

def initialize_posts():
    if not os.path.exists('posts.json'):
        with open('posts.json', 'w') as f:
            json.dump([], f)
    else:
        # Check if the file is properly formatted
        try:
            with open('posts.json', 'r') as f:
                data = json.load(f)
                if not isinstance(data, list):
                    # Reset the file if it's not a list
                    with open('posts.json', 'w') as f:
                        json.dump([], f)
        except:
            # If there's any error reading the file, reset it
            with open('posts.json', 'w') as f:
                json.dump([], f)

# Initialize the data files
initialize_accounts()
initialize_posts()

# Global state
current_user = None

# Helper functions
def load_posts():
    try:
        with open('posts.json', 'r') as f:
            posts = json.load(f)
            if not isinstance(posts, list):
                return []
            return sorted(posts, key=lambda x: x.get('id', 0), reverse=True)
    except:
        return []

def save_posts(posts):
    try:
        with open('posts.json', 'w') as f:
            json.dump(posts, f)
    except:
        pass

def load_accounts():
    try:
        with open('accounts.json', 'r') as f:
            accounts = json.load(f)
            if not isinstance(accounts, dict):
                return {}
            return accounts
    except:
        return {}

def save_accounts(accounts):
    try:
        with open('accounts.json', 'w') as f:
            json.dump(accounts, f)
    except:
        pass

# Function to like a post
def like_post(post_id):
    posts = load_posts()
    for post in posts:
        if post['id'] == post_id:
            post['likes'] += 1
            save_posts(posts)
            ui.notify('Post liked!', color='positive')
            return True
    return False

# UI Pages
@ui.page('/')
def home_page():
    def refresh_posts():
        posts_container.clear()
        with posts_container:
            posts = load_posts()
            if not posts:
                ui.label('No posts available. Be the first to sign up and create a post!').classes('text-gray-500')
            else:
                for post in posts:
                    with ui.card().classes('w-full mb-4'):
                        ui.label(post['title']).classes('text-xl font-bold')
                        with ui.row().classes('justify-between'):
                            ui.label(f"Author: {post['author']}").classes('text-gray-600')
                            ui.label(f"Likes: {post['likes']}").classes('text-gray-600')
                        
                        # Convert markdown to HTML
                        content_html = markdown.markdown(post['content'])
                        ui.html(content_html).classes('mt-2')
                        
                        with ui.row():
                            ui.button('View Post', on_click=lambda p=post: view_post(p['id'])).classes('mr-2')
                            # Added like button
                            ui.button('Like', on_click=lambda p=post: like_post(p['id'])).props('outline').classes('mr-2')
                            if current_user and current_user == post['author']:
                                ui.button('Edit', on_click=lambda p=post: edit_post(p['id'])).props('outline')
    
    # Changed header color from blue to light green
    with ui.header().classes('bg-green-300 text-white'):
        with ui.row().classes('w-full max-w-3xl mx-auto justify-between items-center p-4'):
            ui.label('Social Feed').classes('text-2xl font-bold')
            with ui.row():
                if current_user:
                    ui.button(f"{current_user}'s Dashboard", on_click=lambda: ui.navigate.to('/dashboard')).props('flat')
                    ui.button('New Post', on_click=lambda: ui.navigate.to('/editor')).props('flat')
                    ui.button('Logout', on_click=logout).props('flat')
                else:
                    # Fixed sign up and sign in buttons
                    ui.button('Login', on_click=lambda: ui.navigate.to('/login')).props('flat')
                    ui.button('Sign Up', on_click=lambda: ui.navigate.to('/signup')).props('flat')
    
    with ui.column().classes('w-full max-w-3xl mx-auto p-4'):
        ui.label('Recent Posts').classes('text-2xl font-bold mb-4')
        posts_container = ui.column().classes('w-full')
        refresh_posts()

@ui.page('/login')
def login_page():
    def do_login():
        nonlocal error_message
        error_message.text = ''
        
        username = username_input.value
        password = password_input.value
        
        if not username or not password:
            error_message.text = 'Username and password are required'
            return
        
        accounts = load_accounts()
        if username in accounts and check_password_hash(accounts[username], password):
            global current_user
            current_user = username
            ui.notify('Login successful!', color='positive')
            ui.navigate.to('/dashboard')
        else:
            error_message.text = 'Invalid username or password'
    
    with ui.column().classes('w-full max-w-md mx-auto p-4'):
        ui.label('Login').classes('text-2xl font-bold mb-6')
        
        with ui.card().classes('w-full p-6'):
            username_input = ui.input('Username', placeholder='Enter your username')
            password_input = ui.input('Password', placeholder='Enter your password', password=True)
            
            error_message = ui.label().classes('text-red-500 mb-4')
            
            ui.button('Login', on_click=do_login).classes('w-full')
            
            ui.button('Create an account', on_click=lambda: ui.navigate.to('/signup')).props('flat').classes('mt-4')

@ui.page('/signup')
def signup_page():
    def do_signup():
        nonlocal error_message
        error_message.text = ''
        
        username = username_input.value
        password = password_input.value
        
        if not username or not password:
            error_message.text = 'Username and password are required'
            return
        
        accounts = load_accounts()
        if username in accounts:
            error_message.text = 'Username already exists'
            return
        
        accounts[username] = generate_password_hash(password)
        save_accounts(accounts)
        
        global current_user
        current_user = username
        ui.notify('Account created successfully!', color='positive')
        ui.navigate.to('/dashboard')
    
    with ui.column().classes('w-full max-w-md mx-auto p-4'):
        ui.label('Sign Up').classes('text-2xl font-bold mb-6')
        
        with ui.card().classes('w-full p-6'):
            username_input = ui.input('Username', placeholder='Choose a username')
            password_input = ui.input('Password', placeholder='Choose a password', password=True)
            
            error_message = ui.label().classes('text-red-500 mb-4')
            
            ui.button('Sign Up', on_click=do_signup).classes('w-full')
            
            ui.button('Already have an account?', on_click=lambda: ui.navigate.to('/login')).props('flat').classes('mt-4')

@ui.page('/dashboard')
def dashboard_page():
    global current_user
    if not current_user:
        ui.navigate.to('/login')
        return
    
    def refresh_posts():
        posts_container.clear()
        with posts_container:
            posts = load_posts()
            user_posts = [post for post in posts if post['author'] == current_user]
            
            if not user_posts:
                ui.label("You haven't created any posts yet.").classes('text-gray-500')
            else:
                for post in user_posts:
                    with ui.card().classes('w-full mb-4'):
                        ui.label(post['title']).classes('text-xl font-bold')
                        with ui.row().classes('justify-between'):
                            ui.label(f"Likes: {post['likes']}").classes('text-gray-600')
                            ui.label(f"ID: {post['id']}").classes('text-gray-600')
                        
                        with ui.row():
                            ui.button('View', on_click=lambda p=post: view_post(p['id'])).classes('mr-2')
                            # Added like button
                            ui.button('Like', on_click=lambda p=post: like_post(p['id'])).props('outline').classes('mr-2')
                            ui.button('Edit', on_click=lambda p=post: edit_post(p['id'])).props('outline')
    
    # Changed header color from blue to light green
    with ui.header().classes('bg-green-300 text-white'):
        with ui.row().classes('w-full max-w-3xl mx-auto justify-between items-center p-4'):
            ui.label(f"{current_user}'s Dashboard").classes('text-2xl font-bold')
            with ui.row():
                ui.button('Home', on_click=lambda: ui.navigate.to('/')).props('flat')
                ui.button('New Post', on_click=lambda: ui.navigate.to('/editor')).props('flat')
                ui.button('Logout', on_click=logout).props('flat')
    
    with ui.column().classes('w-full max-w-3xl mx-auto p-4'):
        ui.button('Create New Post', on_click=lambda: ui.navigate.to('/editor')).classes('mb-4')
        
        posts_container = ui.column().classes('w-full')
        refresh_posts()

@ui.page('/editor')
def editor_page():
    global current_user
    if not current_user:
        ui.navigate.to('/login')
        return
    
    def save_post():
        nonlocal error_message
        error_message.text = ''
        
        title = title_input.value
        content = content_input.value
        
        if not title or not content:
            error_message.text = 'Title and content are required'
            return
        
        posts = load_posts()
        next_id = max([post.get('id', 0) for post in posts], default=0) + 1
        new_post = {
            "id": next_id,
            "author": current_user,
            "title": title,
            "content": content,
            "likes": 0
        }
        posts.append(new_post)
        save_posts(posts)
        ui.notify('Post created successfully!', color='positive')
        ui.navigate.to('/dashboard')
    
    # Changed header color from blue to light green
    with ui.header().classes('bg-green-300 text-white'):
        with ui.row().classes('w-full max-w-3xl mx-auto justify-between items-center p-4'):
            ui.label('Create New Post').classes('text-2xl font-bold')
            with ui.row():
                ui.button('Dashboard', on_click=lambda: ui.navigate.to('/dashboard')).props('flat')
                ui.button('Home', on_click=lambda: ui.navigate.to('/')).props('flat')
                ui.button('Logout', on_click=logout).props('flat')
    
    with ui.column().classes('w-full max-w-3xl mx-auto p-4'):
        with ui.card().classes('w-full p-6'):
            title_input = ui.input('Title', placeholder='Enter post title')
            content_input = ui.textarea('Content (Markdown)', placeholder='Write your post in Markdown format...').classes('h-64')
            
            error_message = ui.label().classes('text-red-500 mb-4')
            
            ui.button('Save Post', on_click=save_post).classes('w-full')
            
            with ui.expansion('Markdown Quick Reference').classes('mt-4'):
                ui.markdown("""
                # Heading 1
                ## Heading 2
                *Italic*
                **Bold**
                [Link](http://example.com)
                ![Image](image.jpg)
                - List item
                1. List item
                """)

@ui.page('/editor/{post_id}')
def edit_page(post_id: int):
    global current_user
    if not current_user:
        ui.navigate.to('/login')
        return
    
    # Load the post
    posts = load_posts()
    current_post = None
    for post in posts:
        if post['id'] == post_id and post['author'] == current_user:
            current_post = post
            break
    
    if not current_post:
        ui.label('Post not found or you do not have permission to edit it').classes('text-red-500')
        return
    
    def save_post():
        nonlocal error_message
        error_message.text = ''
        
        title = title_input.value
        content = content_input.value
        
        if not title or not content:
            error_message.text = 'Title and content are required'
            return
        
        # Update the post
        for post in posts:
            if post['id'] == current_post['id']:
                post['title'] = title
                post['content'] = content
                break
        
        save_posts(posts)
        ui.notify('Post updated successfully!', color='positive')
        ui.navigate.to('/dashboard')
    
    # Changed header color from blue to light green
    with ui.header().classes('bg-green-300 text-white'):
        with ui.row().classes('w-full max-w-3xl mx-auto justify-between items-center p-4'):
            ui.label('Edit Post').classes('text-2xl font-bold')
            with ui.row():
                ui.button('Dashboard', on_click=lambda: ui.navigate.to('/dashboard')).props('flat')
                ui.button('Home', on_click=lambda: ui.navigate.to('/')).props('flat')
                ui.button('Logout', on_click=logout).props('flat')
    
    with ui.column().classes('w-full max-w-3xl mx-auto p-4'):
        with ui.card().classes('w-full p-6'):
            title_input = ui.input('Title', value=current_post['title'])
            content_input = ui.textarea('Content (Markdown)', value=current_post['content']).classes('h-64')
            
            error_message = ui.label().classes('text-red-500 mb-4')
            
            ui.button('Save Post', on_click=save_post).classes('w-full')
            
            with ui.expansion('Markdown Quick Reference').classes('mt-4'):
                ui.markdown("""
                # Heading 1
                ## Heading 2
                *Italic*
                **Bold**
                [Link](http://example.com)
                ![Image](image.jpg)
                - List item
                1. List item
                """)

def view_post(post_id: int):
    # Load the post
    posts = load_posts()
    post_to_view = None
    for post in posts:
        if post['id'] == post_id:
            post_to_view = post
            break
    
    if not post_to_view:
        ui.notify('Post not found', color='negative')
        return
    
    # Create a dialog to show the post
    with ui.dialog() as dialog, ui.card():
        ui.label(post_to_view['title']).classes('text-2xl font-bold mb-2')
        with ui.row().classes('justify-between mb-4'):
            ui.label(f"Author: {post_to_view['author']}").classes('text-gray-600')
            ui.label(f"Likes: {post_to_view['likes']}").classes('text-gray-600')
        
        # Convert markdown to HTML
        content_html = markdown.markdown(post_to_view['content'])
        ui.html(content_html).classes('mb-4')
        
        with ui.row():
            ui.button('Close', on_click=dialog.close)
            # Added like button in the dialog
            ui.button('Like', on_click=lambda: like_post(post_to_view['id'])).props('outline')
            if current_user and current_user == post_to_view['author']:
                ui.button('Edit', on_click=lambda: (dialog.close(), ui.navigate.to(f'/editor/{post_id}')))
    
    dialog.open()

def edit_post(post_id: int):
    ui.navigate.to(f'/editor/{post_id}')

def logout():
    global current_user
    current_user = None
    ui.notify('Logged out successfully', color='info')
    ui.navigate.to('/')

# Run the app
ui.run(title='Social Feed', port=5000)