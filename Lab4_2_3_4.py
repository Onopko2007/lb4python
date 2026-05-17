import json
import hashlib
from xml.etree import ElementTree as ET

# --- Блок SQLAlchemy (Задание 2 и 3) ---
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()

class UserSQL(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    login = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class AuthorSQL(Base):
    __tablename__ = 'authors'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    country = Column(String)
    years = Column(String) # Формат "1828-1910"
    books = relationship("BookSQL", back_populates="author", cascade="all, delete-orphan")

class BookSQL(Base):
    __tablename__ = 'books'
    id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey('authors.id'), nullable=False)
    title = Column(String, nullable=False)
    pages = Column(Integer)
    publisher = Column(String)
    year = Column(Integer)
    author = relationship("AuthorSQL", back_populates="books")

# --- Сервисный класс бизнес-логики СУБД ---
class LibraryManager:
    def __init__(self, mode='sql'):
        self.mode = mode # 'sql' или 'mongo'
        if self.mode == 'sql':
            self.engine = create_engine('sqlite:///library.db')
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            self.session = self.Session()
            self._seed_admin_sql()
        else:
            from pymongo import MongoClient
            self.client = MongoClient('mongodb://localhost:27017/')
            self.db = self.client['library_nosql']
            self._seed_admin_mongo()

    def _seed_admin_sql(self):
        if not self.session.query(UserSQL).filter_by(login='admin').first():
            h = hashlib.sha256('admin123'.encode()).hexdigest()
            self.session.add(UserSQL(login='admin', password_hash=h))
            self.session.commit()

    def _seed_admin_mongo(self):
        if not self.db.users.find_one({'login': 'admin'}):
            h = hashlib.sha256('admin123'.encode()).hexdigest()
            self.db.users.insert_one({'login': 'admin', 'password_hash': h})

    def login(self, username, password):
        h = hashlib.sha256(password.encode()).hexdigest()
        if self.mode == 'sql':
            return self.session.query(UserSQL).filter_by(login=username, password_hash=h).first() is not None
        return self.db.users.find_one({'login': username, 'password_hash': h}) is not None

    def add_author_from_file(self, file_path, file_type='json'):
        """Реализация парсинга файлов для добавления автора (Задание 2)"""
        name, country, years_str = "", "", ""
        if file_type == 'json':
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                name = data.get('name')
                country = data.get('country')
                y = data.get('years', [0, 0])
                years_str = f"{y[0]}-{y[1]}"
        elif file_type == 'xml':
            tree = ET.parse(file_path)
            root = tree.getroot()
            name = root.find('name').text
            country = root.find('country').text
            elem_years = root.find('years')
            years_str = f"{elem_years.get('born')}-{elem_years.get('died')}"

        if self.mode == 'sql':
            author = AuthorSQL(name=name, country=country, years=years_str)
            self.session.add(author)
            self.session.commit()
        else:
            last = self.db.authors.find_one(sort=[("id", -1)])
            new_id = (last['id'] + 1) if last else 1
            self.db.authors.insert_one({'id': new_id, 'name': name, 'country': country, 'years': years_str})

    # --- Комплексные аналитические запросы (Задание 3 и 4) ---
    def run_queries(self, x_year=1800, y_year=1900, min_pages=300):
        print(f"\n--- Выполнение аналитических срезов ({self.mode.upper()}) ---")
        
        if self.mode == 'sql':
            # 1. Авторы, родившиеся между X и Y годами
            # Извлекаем левую границу из строки "1828-1910"
            all_authors = self.session.query(AuthorSQL).all()
            print(f"Авторы, родившиеся между {x_year} и {y_year}:")
            for a in all_authors:
                try:
                    born = int(a.years.split('-')[0])
                    if x_year <= born <= y_year:
                        print(f" - {a.name} ({a.years})")
                except: continue

            # 2. Книги авторов из России
            ru_books = self.session.query(BookSQL).join(AuthorSQL).filter(AuthorSQL.country == 'Russia').all()
            print("Книги авторов из России:")
            for b in ru_books: print(f" - '{b.title}' ({b.author.name})")

            # 3. Книги с количеством страниц > min_pages
            thick_books = self.session.query(BookSQL).filter(BookSQL.pages > min_pages).all()
            print(f"Книги, в которых более {min_pages} страниц:")
            for b in thick_books: print(f" - '{b.title}' ({b.pages} стр.)")
            
        else: # NoSQL MongoDB реализация
            # 1. Авторы между X и Y
            print(f"Авторы, родившиеся между {x_year} и {y_year}:")
            for a in self.db.authors.find():
                try:
                    born = int(a['years'].split('-')[0])
                    if x_year <= born <= y_year:
                        print(f" - {a['name']} ({a['years']})")
                except: continue

            # 2. Книги авторов из России
            ru_authors_ids = [a['id'] for a in self.db.authors.find({'country': 'Russia'})]
            print("Книги авторов из России:")
            for b in self.db.books.find({'author_id': {'$in': ru_authors_ids}}):
                print(f" - '{b['title']}'")

            # 3. Книги с количеством страниц > min_pages
            print(f"Книги, в которых более {min_pages} страниц:")
            for b in self.db.books.find({'pages': {'$gt': min_pages}}):
                print(f" - '{b['title']}' ({b['pages']} стр.)")

# Пример вызова для проверки архитектуры
if __name__ == '__main__':
    # Тест реляционного движка
    mgr_sql = LibraryManager(mode='sql')
    if mgr_sql.login('admin', 'admin123'):
        print("Авторизация в системе успешна!")
    
    # Симуляция ручного создания файлов для импорта по ТЗ
    with open("tolstoi.json", "w") as f:
        f.write('{"name": "L.N.Tolstoi", "country": "Russia", "years": [1828, 1910]}')
        
    mgr_sql.add_author_from_file("tolstoi.json", "json")
    mgr_sql.run_queries(1800, 1900, 200)
