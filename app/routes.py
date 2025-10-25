from flask import Blueprint, render_template, flash, redirect, url_for, request
from app import db
from app.models import User, Tweet, Like
from flask_login import login_user, current_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash

main = Blueprint('main', __name__)

@main.route('/')
@main.route('/home')
def home():
    tweets = Tweet.query.order_by(Tweet.date_posted.desc()).all()
    return render_template('home.html', tweets=tweets)

@main.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists!')
            return redirect(url_for('main.signup'))
        new_user = User(username=username, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please log in.')
        return redirect(url_for('main.login'))
    return render_template('signup.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('main.home'))
        flash('Login failed. Check username and password.')
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))

@main.route('/post', methods=['GET', 'POST'])
@login_required
def post_tweet():
    if request.method == 'POST':
        content = request.form.get('content')
        if content and len(content) <= 280:
            tweet = Tweet(content=content, author=current_user)
            db.session.add(tweet)
            db.session.commit()
            flash('Tweet posted!')
            return redirect(url_for('main.home'))
        flash('Tweet cannot be empty or longer than 280 characters!')
    return render_template('post_tweet.html')

@main.route('/edit/<int:tweet_id>', methods=['GET', 'POST'])
@login_required
def edit_tweet(tweet_id):
    tweet = Tweet.query.get_or_404(tweet_id)
    if tweet.author != current_user:
        flash('You can only edit your own tweets!')
        return redirect(url_for('main.home'))
    if request.method == 'POST':
        content = request.form.get('content')
        if content and len(content) <= 280:
            tweet.content = content
            db.session.commit()
            flash('Tweet updated!')
            return redirect(url_for('main.home'))
        flash('Tweet cannot be empty or longer than 280 characters!')
    return render_template('edit_tweet.html', tweet=tweet)

@main.route('/delete/<int:tweet_id>')
@login_required
def delete_tweet(tweet_id):
    tweet = Tweet.query.get_or_404(tweet_id)
    if tweet.author != current_user:
        flash('You can only delete your own tweets!')
        return redirect(url_for('main.home'))
    db.session.delete(tweet)
    db.session.commit()
    flash('Tweet deleted!')
    return redirect(url_for('main.home'))

@main.route('/like/<int:tweet_id>')
@login_required
def like_tweet(tweet_id):
    tweet = Tweet.query.get_or_404(tweet_id)
    like = Like.query.filter_by(user_id=current_user.id, tweet_id=tweet_id).first()
    if not like:
        new_like = Like(user_id=current_user.id, tweet_id=tweet_id)
        db.session.add(new_like)
        db.session.commit()
        flash('Tweet liked!')
    else:
        flash('You already liked this tweet!')
    return redirect(url_for('main.home'))