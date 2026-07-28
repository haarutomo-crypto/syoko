import sqlite3
from flask import Flask, render_template, request, jsonify, g

app = Flask(__name__)
DATABASE = 'books.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/books', methods=['GET'])
def get_books():
    db = get_db()
    cur = db.execute('SELECT * FROM books ORDER BY id DESC')
    books = cur.fetchall()
    books_list = [{'id': row['id'], 'title': row['title'], 'author': row['author'], 'status': row['status'], 'memo': row['memo'], 'rating': row['rating']} for row in books]
    return jsonify(books_list)

@app.route('/api/books', methods=['POST'])
def add_book():
    data = request.get_json()
    if not data or not 'title' in data:
        return jsonify({'error': 'Title is required'}), 400

    title = data['title']
    author = data.get('author', '')
    status = data.get('status', 'unread')
    memo = data.get('memo', '')
    rating = data.get('rating', None)

    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO books (title, author, status, memo, rating) VALUES (?, ?, ?, ?, ?)', (title, author, status, memo, rating))
    db.commit()

    return jsonify({'id': cur.lastrowid, 'title': title, 'author': author, 'status': status, 'memo': memo, 'rating': rating}), 201

@app.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    db = get_db()
    cur = db.cursor()

    # Check if book exists
    cur.execute('SELECT * FROM books WHERE id = ?', (book_id,))
    book = cur.fetchone()
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    title = data.get('title', book['title'])
    author = data.get('author', book['author'])
    status = data.get('status', book['status'])
    memo = data.get('memo', book['memo'])
    rating = data.get('rating', book['rating'])

    cur.execute('UPDATE books SET title = ?, author = ?, status = ?, memo = ?, rating = ? WHERE id = ?',
                (title, author, status, memo, rating, book_id))
    db.commit()

    return jsonify({'id': book_id, 'title': title, 'author': author, 'status': status, 'memo': memo, 'rating': rating}), 200

@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    db = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM books WHERE id = ?', (book_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({'error': 'Book not found'}), 404
    return jsonify({'message': 'Book deleted'})

if __name__ == '__main__':
    # 0.0.0.0 makes it accessible from the local network (e.g. smartphone via Wi-Fi)
    app.run(host='0.0.0.0', port=5000, debug=True)
