import pytest
import sqlite3
import os
import json
from app import app, DATABASE

@pytest.fixture
def client():
    # Use an in-memory database for testing
    app.config['TESTING'] = True

    # We need to override the database to a test file or memory
    # But since app.py hardcodes DATABASE, let's use a temporary test db
    test_db = 'test_books.db'

    # Save the original DATABASE and patch it
    import app as myapp
    original_db = myapp.DATABASE
    myapp.DATABASE = test_db

    # Create the test database schema
    conn = sqlite3.connect(test_db)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            status TEXT DEFAULT 'unread',
            memo TEXT,
            rating INTEGER
        )
    ''')
    conn.commit()
    conn.close()

    with app.test_client() as client:
        yield client

    # Teardown
    myapp.DATABASE = original_db
    if os.path.exists(test_db):
        os.remove(test_db)

def test_index_page(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert b'<!DOCTYPE html>' in rv.data

def test_add_book(client):
    rv = client.post('/api/books',
                     data=json.dumps({'title': 'Test Book', 'author': 'Test Author', 'status': 'unread'}),
                     content_type='application/json')
    assert rv.status_code == 201
    data = json.loads(rv.data)
    assert data['title'] == 'Test Book'
    assert 'id' in data

def test_add_book_with_memo_rating(client):
    rv = client.post('/api/books',
                     data=json.dumps({
                         'title': 'Reviewed Book',
                         'author': 'Reviewer',
                         'status': 'read',
                         'memo': 'Great book!',
                         'rating': 5
                     }),
                     content_type='application/json')
    assert rv.status_code == 201
    data = json.loads(rv.data)
    assert data['title'] == 'Reviewed Book'
    assert data['memo'] == 'Great book!'
    assert data['rating'] == 5

def test_get_books(client):
    # First add a book
    client.post('/api/books',
                data=json.dumps({'title': 'Test Book', 'author': 'Test Author', 'status': 'unread'}),
                content_type='application/json')

    # Then get books
    rv = client.get('/api/books')
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert len(data) >= 1
    assert data[0]['title'] == 'Test Book'

def test_update_book(client):
    # Add a book
    post_rv = client.post('/api/books',
                          data=json.dumps({'title': 'Update Me', 'author': 'Old Author', 'status': 'unread'}),
                          content_type='application/json')
    book_id = json.loads(post_rv.data)['id']

    # Update the book
    put_rv = client.put(f'/api/books/{book_id}',
                        data=json.dumps({
                            'title': 'Updated Title',
                            'author': 'New Author',
                            'status': 'read',
                            'memo': 'Now I have read it',
                            'rating': 4
                        }),
                        content_type='application/json')

    assert put_rv.status_code == 200
    put_data = json.loads(put_rv.data)
    assert put_data['title'] == 'Updated Title'
    assert put_data['author'] == 'New Author'
    assert put_data['status'] == 'read'
    assert put_data['memo'] == 'Now I have read it'
    assert put_data['rating'] == 4

    # Verify by getting the list
    get_rv = client.get('/api/books')
    books = json.loads(get_rv.data)
    updated_book = next(b for b in books if b['id'] == book_id)
    assert updated_book['memo'] == 'Now I have read it'

def test_delete_book(client):
    # Add a book
    post_rv = client.post('/api/books',
                          data=json.dumps({'title': 'Delete Me', 'author': 'Delete Author', 'status': 'unread'}),
                          content_type='application/json')
    post_data = json.loads(post_rv.data)
    book_id = post_data['id']

    # Delete the book
    del_rv = client.delete(f'/api/books/{book_id}')
    assert del_rv.status_code == 200

    # Verify it's deleted by fetching all books
    get_rv = client.get('/api/books')
    get_data = json.loads(get_rv.data)
    for book in get_data:
        assert book['id'] != book_id

def test_add_book_no_title(client):
    rv = client.post('/api/books',
                     data=json.dumps({'author': 'No Title Author'}),
                     content_type='application/json')
    assert rv.status_code == 400
