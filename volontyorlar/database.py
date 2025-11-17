import sqlite3
from typing import Optional, List, Dict
from datetime import datetime


class Database:
    """SQLite bazasi bilan ishlash uchun klass"""

    def __init__(self, db_path: str = "volunteers.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        """Bazaga ulanish"""
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Bazani yaratish va jadvallani tuzish"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Volontyorlar jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS volunteers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ism TEXT NOT NULL,
                familiya TEXT NOT NULL,
                otasining_ismi TEXT,
                tugilgan_kun INTEGER,
                tugilgan_oy INTEGER,
                tugilgan_yil INTEGER,
                oqish_joyi TEXT,
                telefon TEXT,
                rasm_file_id TEXT,
                tg_id INTEGER UNIQUE
            )
        """)

        # Tadbirlar jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nomi TEXT NOT NULL,
                sana TEXT NOT NULL,
                status TEXT DEFAULT 'open'
            )
        """)

        # Qatnashish jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL,
                volunteer_id INTEGER NOT NULL,
                reja_holati TEXT,
                real_holat TEXT DEFAULT 'belgilanmagan',
                FOREIGN KEY (event_id) REFERENCES events(id),
                FOREIGN KEY (volunteer_id) REFERENCES volunteers(id),
                UNIQUE(event_id, volunteer_id)
            )
        """)

        conn.commit()
        conn.close()

    # VOLONTYORLAR BILAN ISHLASH

    def add_volunteer(self, data: Dict) -> int:
        """Yangi volontyorni qo'shish"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO volunteers 
            (ism, familiya, otasining_ismi, tugilgan_kun, tugilgan_oy, 
             tugilgan_yil, oqish_joyi, telefon, rasm_file_id, tg_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('ism'),
            data.get('familiya'),
            data.get('otasining_ismi'),
            data.get('tugilgan_kun'),
            data.get('tugilgan_oy'),
            data.get('tugilgan_yil'),
            data.get('oqish_joyi'),
            data.get('telefon'),
            data.get('rasm_file_id'),
            data.get('tg_id')
        ))

        volunteer_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return volunteer_id

    def get_all_volunteers(self) -> List[Dict]:
        """Barcha volontyorlarni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM volunteers")
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_volunteer_by_id(self, volunteer_id: int) -> Optional[Dict]:
        """ID bo'yicha volontyorni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM volunteers WHERE id = ?", (volunteer_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def get_volunteer_by_tg_id(self, tg_id: int) -> Optional[Dict]:
        """Telegram ID bo'yicha volontyorni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM volunteers WHERE tg_id = ?", (tg_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def delete_volunteer(self, volunteer_id: int) -> bool:
        """Volontyorni o'chirish"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Avval attendance jadvalidan o'chirish
        cursor.execute("DELETE FROM attendance WHERE volunteer_id = ?", (volunteer_id,))

        # Keyin volontyorni o'chirish
        cursor.execute("DELETE FROM volunteers WHERE id = ?", (volunteer_id,))

        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    # TADBIRLAR BILAN ISHLASH

    def create_event(self, nomi: str, sana: str) -> int:
        """Yangi tadbir yaratish"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO events (nomi, sana, status)
            VALUES (?, ?, 'open')
        """, (nomi, sana))

        event_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return event_id

    def get_all_events(self) -> List[Dict]:
        """Barcha tadbirlarni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM events ORDER BY sana DESC")
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_event_by_id(self, event_id: int) -> Optional[Dict]:
        """ID bo'yicha tadbirni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM events WHERE id = ?", (event_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def close_event(self, event_id: int):
        """Tadbirni yopish"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("UPDATE events SET status = 'closed' WHERE id = ?", (event_id,))
        conn.commit()
        conn.close()

    # QATNASHISH BILAN ISHLASH

    def set_plan_status(self, event_id: int, volunteer_id: int, status: str):
        """Volontyorning reja holatini belgilash (boraman/bormayman)"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO attendance (event_id, volunteer_id, reja_holati)
            VALUES (?, ?, ?)
            ON CONFLICT(event_id, volunteer_id) 
            DO UPDATE SET reja_holati = ?
        """, (event_id, volunteer_id, status, status))

        conn.commit()
        conn.close()

    def set_real_status(self, event_id: int, volunteer_id: int, status: str):
        """Volontyorning real holatini belgilash (keldi/kelmadi)"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE attendance 
            SET real_holat = ?
            WHERE event_id = ? AND volunteer_id = ?
        """, (status, event_id, volunteer_id))

        conn.commit()
        conn.close()

    def get_event_attendance(self, event_id: int) -> List[Dict]:
        """Tadbir bo'yicha barcha qatnashishlarni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                v.id as volunteer_id,
                v.ism,
                v.familiya,
                v.tg_id,
                a.reja_holati,
                a.real_holat
            FROM volunteers v
            LEFT JOIN attendance a ON v.id = a.volunteer_id AND a.event_id = ?
            ORDER BY v.familiya, v.ism
        """, (event_id,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_volunteer_statistics(self) -> List[Dict]:
        """Barcha volontyorlar statistikasini olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                v.id,
                v.ism,
                v.familiya,
                COUNT(CASE WHEN a.reja_holati = 'boraman' THEN 1 END) as reja_boraman,
                COUNT(CASE WHEN a.real_holat = 'keldi' THEN 1 END) as keldi,
                COUNT(CASE WHEN a.real_holat = 'kelmadi' THEN 1 END) as kelmadi
            FROM volunteers v
            LEFT JOIN attendance a ON v.id = a.volunteer_id
            GROUP BY v.id
            ORDER BY v.familiya, v.ism
        """)

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_attendance_by_volunteer(self, volunteer_id: int) -> List[Dict]:
        """Bitta volontyor uchun barcha tadbirlardagi qatnashishini olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                e.nomi,
                e.sana,
                a.reja_holati,
                a.real_holat
            FROM events e
            LEFT JOIN attendance a ON e.id = a.event_id AND a.volunteer_id = ?
            ORDER BY e.sana DESC
        """, (volunteer_id,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]