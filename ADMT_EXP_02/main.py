# import os
# import psycopg2
# import time
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()
# conn_string = os.getenv("DATABASE_URL")

# try:
#     with psycopg2.connect(conn_string) as conn:
#         print("\Connection established.\n")

#         with conn.cursor() as cur:
#             # Drop existing tables (reverse order of dependency)
#             cur.execute("DROP TABLE IF EXISTS book_genres;")
#             cur.execute("DROP TABLE IF EXISTS books;")
#             cur.execute("DROP TABLE IF EXISTS authors;")
#             cur.execute("DROP TABLE IF EXISTS genres;")
#             cur.execute("DROP TABLE IF EXISTS publishers;")
#             print("  Dropped existing tables.\n")

#             # Create tables
#             cur.execute("""
#                 CREATE TABLE authors (
#                     id SERIAL PRIMARY KEY,
#                     name VARCHAR(255) NOT NULL,
#                     birth_year INT
#                 );
#             """)
#             cur.execute("""
#                 CREATE TABLE genres (
#                     id SERIAL PRIMARY KEY,
#                     name VARCHAR(100) NOT NULL UNIQUE
#                 );
#             """)
#             cur.execute("""
#                 CREATE TABLE publishers (
#                     id SERIAL PRIMARY KEY,
#                     name VARCHAR(255),
#                     country VARCHAR(100)
#                 );
#             """)
#             cur.execute("""
#                 CREATE TABLE books (
#                     id SERIAL PRIMARY KEY,
#                     title VARCHAR(255) NOT NULL,
#                     author VARCHAR(255),
#                     publication_year INT,
#                     in_stock BOOLEAN DEFAULT TRUE,
#                     publisher_id INT REFERENCES publishers(id)
#                 );
#             """)
#             cur.execute("""
#                 CREATE TABLE book_genres (
#                     book_id INT REFERENCES books(id),
#                     genre_id INT REFERENCES genres(id),
#                     PRIMARY KEY (book_id, genre_id)
#                 );
#             """)
#             print(" Tables created.\n")

#             # Insert data
#             cur.executemany("INSERT INTO authors (name, birth_year) VALUES (%s, %s);", [
#                 ("J.D. Salinger", 1919),
#                 ("J.R.R. Tolkien", 1892),
#                 ("George Orwell", 1903),
#                 ("Frank Herbert", 1920),
#             ])
#             cur.executemany("INSERT INTO genres (name) VALUES (%s);", [
#                 ("Fantasy",), ("Science Fiction",), ("Classic",), ("Dystopian",)
#             ])
#             cur.executemany("INSERT INTO publishers (name, country) VALUES (%s, %s);", [
#                 ("Penguin Books", "UK"),
#                 ("HarperCollins", "USA"),
#                 ("Houghton Mifflin", "USA"),
#             ])
#             cur.execute("""
#                 INSERT INTO books (title, author, publication_year, in_stock, publisher_id)
#                 VALUES (%s, %s, %s, %s, %s);
#             """, ("The Catcher in the Rye", "J.D. Salinger", 1951, True, 1))
#             cur.executemany("""
#                 INSERT INTO books (title, author, publication_year, in_stock, publisher_id)
#                 VALUES (%s, %s, %s, %s, %s);
#             """, [
#                 ("The Hobbit", "J.R.R. Tolkien", 1937, True, 2),
#                 ("1984", "George Orwell", 1949, True, 1),
#                 ("Dune", "Frank Herbert", 1965, False, 3),
#             ])
#             cur.executemany("INSERT INTO book_genres (book_id, genre_id) VALUES (%s, %s);", [
#                 (1, 3), (2, 1), (3, 4), (4, 2)
#             ])
#             conn.commit()
#             print(" Data inserted.\n")

#             # ---------- Unoptimized Query ----------
#             start = time.time()
#             cur.execute("""
#                 SELECT b.title, g.name FROM books b
#                 JOIN book_genres bg ON b.id = bg.book_id
#                 JOIN genres g ON bg.genre_id = g.id
#                 WHERE b.in_stock = TRUE;
#             """)
#             results_unopt = cur.fetchall()
#             print("--X-- Unoptimized Query Time:", round(time.time() - start, 4), "seconds")
#             print("Result:", results_unopt)

#             # ---------- Optimized Query (Selection Pushdown) ----------
#             start = time.time()
#             cur.execute("""
#                 SELECT filtered.title, g.name FROM (
#                     SELECT * FROM books WHERE in_stock = TRUE
#                 ) AS filtered
#                 JOIN book_genres bg ON filtered.id = bg.book_id
#                 JOIN genres g ON bg.genre_id = g.id;
#             """)
#             results_opt = cur.fetchall()
#             print("--Y-- Optimized Query Time:", round(time.time() - start, 4), "seconds")
#             print("Result:", results_opt)

#             # ---------- Display all table data ----------
#             print("\n ALL TABLE DATA:\n")
#             tables = ["authors", "genres", "publishers", "books", "book_genres"]
#             for table in tables:
#                 print(f"\n {table.upper()}:")
#                 cur.execute(f"SELECT * FROM {table};")
#                 rows = cur.fetchall()
#                 for row in rows:
#                     print(row)

# except Exception as e:
#     print("\n Connection or Execution failed.")
#     print(e)


import os
import psycopg2
import time
from dotenv import load_dotenv
from tabulate import tabulate

# Load environment variables from .env file
load_dotenv()
conn_string = os.getenv("DATABASE_URL")
conn = None

try:
    with psycopg2.connect(conn_string) as conn:
        print(" Connection established.\n")

        with conn.cursor() as cur:
            # Drop tables
            cur.execute("DROP TABLE IF EXISTS book_genres;")
            cur.execute("DROP TABLE IF EXISTS books;")
            cur.execute("DROP TABLE IF EXISTS authors;")
            cur.execute("DROP TABLE IF EXISTS genres;")
            cur.execute("DROP TABLE IF EXISTS publishers;")
            print(" Dropped existing tables.\n")

            # Create tables
            cur.execute("""
                CREATE TABLE authors (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    birth_year INT
                );
            """)
            cur.execute("""
                CREATE TABLE genres (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL UNIQUE
                );
            """)
            cur.execute("""
                CREATE TABLE publishers (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255),
                    country VARCHAR(100)
                );
            """)
            cur.execute("""
                CREATE TABLE books (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    author VARCHAR(255),
                    publication_year INT,
                    in_stock BOOLEAN DEFAULT TRUE,
                    publisher_id INT REFERENCES publishers(id)
                );
            """)
            cur.execute("""
                CREATE TABLE book_genres (
                    book_id INT REFERENCES books(id),
                    genre_id INT REFERENCES genres(id),
                    PRIMARY KEY (book_id, genre_id)
                );
            """)
            print(" Tables created.\n")

            # Insert data
            cur.executemany("INSERT INTO authors (name, birth_year) VALUES (%s, %s);", [
                ("J.D. Salinger", 1919),
                ("J.R.R. Tolkien", 1892),
                ("George Orwell", 1903),
                ("Frank Herbert", 1920),
            ])
            cur.executemany("INSERT INTO genres (name) VALUES (%s);", [
                ("Fantasy",), ("Science Fiction",), ("Classic",), ("Dystopian",)
            ])
            cur.executemany("INSERT INTO publishers (name, country) VALUES (%s, %s);", [
                ("Penguin Books", "UK"),
                ("HarperCollins", "USA"),
                ("Houghton Mifflin", "USA"),
            ])
            cur.execute("""
                INSERT INTO books (title, author, publication_year, in_stock, publisher_id)
                VALUES (%s, %s, %s, %s, %s);
            """, ("The Catcher in the Rye", "J.D. Salinger", 1951, True, 1))
            cur.executemany("""
                INSERT INTO books (title, author, publication_year, in_stock, publisher_id)
                VALUES (%s, %s, %s, %s, %s);
            """, [
                ("The Hobbit", "J.R.R. Tolkien", 1937, True, 2),
                ("1984", "George Orwell", 1949, True, 1),
                ("Dune", "Frank Herbert", 1965, False, 3),
            ])
            cur.executemany("INSERT INTO book_genres (book_id, genre_id) VALUES (%s, %s);", [
                (1, 3), (2, 1), (3, 4), (4, 2)
            ])
            conn.commit()
            print(" Data inserted.\n")

            # Display all table data
            print(" All Table Contents:\n")
            for table in ["authors", "genres", "publishers", "books", "book_genres"]:
                cur.execute(f"SELECT * FROM {table};")
                rows = cur.fetchall()
                if rows:
                    print(f" {table.upper()} TABLE:")
                    print(tabulate(rows, headers=[desc[0] for desc in cur.description], tablefmt="grid"))
                    print("\n")
                else:
                    print(f"{table} is empty.\n")

            # -------------------------------
            # Optimization Techniques
            # -------------------------------
            def run_query(title, query):
                start = time.time()
                cur.execute(query)
                rows = cur.fetchall()
                elapsed = round(time.time() - start, 4)
                print(f"\n🔍 {title} ({elapsed}s):")
                print(tabulate(rows, headers=[desc[0] for desc in cur.description], tablefmt="grid"))

            # 1. Projection Pushdown
            run_query("Unoptimized: Projection Late",
                      """
                      SELECT b.title, g.name FROM books b
                      JOIN book_genres bg ON b.id = bg.book_id
                      JOIN genres g ON bg.genre_id = g.id
                      WHERE b.in_stock = TRUE;
                      """)

            run_query("Optimized: Projection Pushdown",
                      """
                      SELECT filtered.title, g.name FROM (
                          SELECT id, title FROM books WHERE in_stock = TRUE
                      ) AS filtered
                      JOIN book_genres bg ON filtered.id = bg.book_id
                      JOIN genres g ON bg.genre_id = g.id;
                      """)

            # 2. Selection Pushdown
            run_query("Unoptimized: Join Filter Late",
                      """
                      SELECT * FROM books b
                      JOIN publishers p ON b.publisher_id = p.id
                      WHERE p.country = 'USA';
                      """)

            run_query("Optimized: Selection Pushdown",
                      """
                      SELECT * FROM (
                          SELECT * FROM publishers WHERE country = 'USA'
                      ) AS p
                      JOIN books b ON b.publisher_id = p.id;
                      """)

            # 3. Index Simulation
            run_query("Without Index Simulation",
                      "SELECT * FROM books WHERE publication_year > 1950;")

            # 4. OR vs UNION
            run_query("OR Query",
                      """
                      SELECT * FROM books
                      WHERE publication_year = 1937 OR publication_year = 1949;
                      """)

            run_query("UNION Query (Optimized)",
                      """
                      SELECT * FROM books WHERE publication_year = 1937
                      UNION
                      SELECT * FROM books WHERE publication_year = 1949;
                      """)

            # 5. Subquery Flattening
            run_query("Subquery IN",
                      """
                      SELECT * FROM books WHERE id IN (
                          SELECT book_id FROM book_genres WHERE genre_id = 1
                      );
                      """)

            run_query("Flattened JOIN (Optimized)",
                      """
                      SELECT b.* FROM books b
                      JOIN book_genres bg ON b.id = bg.book_id
                      WHERE bg.genre_id = 1;
                      """)

except Exception as e:
    print(" Connection or execution failed.")
    print(e)
