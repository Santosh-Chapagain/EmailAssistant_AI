"""
Database module for EmailBot
Handles storage of email history, drafts, templates, and feedback patterns
"""

import sqlite3
from datetime import datetime
from pathlib import Path
import json
from typing import List, Dict, Optional

# Database path
DB_PATH = Path(__file__).parent.parent / "emailbot.db"


class EmailDatabase:
    """Database manager for EmailBot"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or str(DB_PATH)
        self.init_database()

    def get_connection(self):
        """Create database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Email history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipient_name TEXT NOT NULL,
                recipient_email TEXT NOT NULL,
                subject TEXT NOT NULL,
                context TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL,
                generation_count INTEGER DEFAULT 1,
                feedback_used TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                sent_at TIMESTAMP
            )
        ''')

        # Drafts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipient_name TEXT NOT NULL,
                recipient_email TEXT,
                subject TEXT NOT NULL,
                context TEXT NOT NULL,
                body TEXT,
                generation_count INTEGER DEFAULT 0,
                feedback_history TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Templates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                description TEXT,
                recipient_placeholder TEXT,
                subject_template TEXT NOT NULL,
                context_template TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usage_count INTEGER DEFAULT 0
            )
        ''')

        # Feedback patterns table (learning what works)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                feedback TEXT NOT NULL,
                category TEXT,
                effectiveness_score INTEGER DEFAULT 5,
                usage_count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.commit()
        conn.close()

    # Email History Methods
    def save_sent_email(self, recipient_name: str, recipient_email: str,
                        subject: str, context: str, body: str,
                        generation_count: int, feedback_used: List[str]) -> int:
        """Save a sent email to history"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO email_history 
            (recipient_name, recipient_email, subject, context, body, status, 
             generation_count, feedback_used, sent_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (recipient_name, recipient_email, subject, context, body,
              'sent', generation_count, json.dumps(feedback_used),
              datetime.now()))

        email_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return email_id

    def get_email_history(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get email history with pagination"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM email_history 
            ORDER BY sent_at DESC 
            LIMIT ? OFFSET ?
        ''', (limit, offset))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def search_email_history(self, search_term: str) -> List[Dict]:
        """Search email history"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM email_history 
            WHERE recipient_name LIKE ? 
               OR recipient_email LIKE ?
               OR subject LIKE ?
               OR context LIKE ?
            ORDER BY sent_at DESC
        ''', (f'%{search_term}%', f'%{search_term}%',
              f'%{search_term}%', f'%{search_term}%'))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_email_by_id(self, email_id: int) -> Optional[Dict]:
        """Get specific email by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM email_history WHERE id = ?', (email_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def delete_email_history(self, email_id: int) -> bool:
        """Delete email from history"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('DELETE FROM email_history WHERE id = ?', (email_id,))
        affected = cursor.rowcount

        conn.commit()
        conn.close()

        return affected > 0

    # Draft Methods
    def save_draft(self, recipient_name: str, subject: str, context: str,
                   recipient_email: str = None, body: str = None,
                   generation_count: int = 0, feedback_history: List[str] = None) -> int:
        """Save email draft"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO drafts 
            (recipient_name, recipient_email, subject, context, body, 
             generation_count, feedback_history, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (recipient_name, recipient_email, subject, context, body,
              generation_count, json.dumps(feedback_history or []),
              datetime.now()))

        draft_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return draft_id

    def update_draft(self, draft_id: int, body: str = None,
                     generation_count: int = None,
                     feedback_history: List[str] = None) -> bool:
        """Update existing draft"""
        conn = self.get_connection()
        cursor = conn.cursor()

        updates = []
        params = []

        if body is not None:
            updates.append('body = ?')
            params.append(body)

        if generation_count is not None:
            updates.append('generation_count = ?')
            params.append(generation_count)

        if feedback_history is not None:
            updates.append('feedback_history = ?')
            params.append(json.dumps(feedback_history))

        updates.append('updated_at = ?')
        params.append(datetime.now())
        params.append(draft_id)

        cursor.execute(f'''
            UPDATE drafts 
            SET {', '.join(updates)}
            WHERE id = ?
        ''', params)

        affected = cursor.rowcount
        conn.commit()
        conn.close()

        return affected > 0

    def get_drafts(self, limit: int = 50) -> List[Dict]:
        """Get all drafts"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM drafts 
            ORDER BY updated_at DESC 
            LIMIT ?
        ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_draft_by_id(self, draft_id: int) -> Optional[Dict]:
        """Get specific draft by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM drafts WHERE id = ?', (draft_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def delete_draft(self, draft_id: int) -> bool:
        """Delete draft"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('DELETE FROM drafts WHERE id = ?', (draft_id,))
        affected = cursor.rowcount

        conn.commit()
        conn.close()

        return affected > 0

    # Template Methods
    def save_template(self, name: str, category: str, subject_template: str,
                      context_template: str, description: str = None,
                      recipient_placeholder: str = "Recipient") -> int:
        """Save email template"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO templates 
                (name, category, description, recipient_placeholder,
                 subject_template, context_template)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, category, description, recipient_placeholder,
                  subject_template, context_template))

            template_id = cursor.lastrowid
            conn.commit()
            return template_id
        except sqlite3.IntegrityError:
            return -1  # Template name already exists
        finally:
            conn.close()

    def get_templates(self, category: str = None) -> List[Dict]:
        """Get templates, optionally filtered by category"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if category:
            cursor.execute('''
                SELECT * FROM templates 
                WHERE category = ?
                ORDER BY usage_count DESC, name
            ''', (category,))
        else:
            cursor.execute('''
                SELECT * FROM templates 
                ORDER BY category, usage_count DESC, name
            ''')

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_template_by_id(self, template_id: int) -> Optional[Dict]:
        """Get specific template by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM templates WHERE id = ?', (template_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def increment_template_usage(self, template_id: int):
        """Increment template usage counter"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE templates 
            SET usage_count = usage_count + 1 
            WHERE id = ?
        ''', (template_id,))

        conn.commit()
        conn.close()

    def delete_template(self, template_id: int) -> bool:
        """Delete template"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('DELETE FROM templates WHERE id = ?', (template_id,))
        affected = cursor.rowcount

        conn.commit()
        conn.close()

        return affected > 0

    # Feedback Pattern Methods
    def record_feedback(self, feedback: str, category: str = "general"):
        """Record feedback for pattern learning"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Check if similar feedback exists
        cursor.execute('''
            SELECT id, usage_count FROM feedback_patterns 
            WHERE LOWER(feedback) = LOWER(?)
        ''', (feedback,))

        existing = cursor.fetchone()

        if existing:
            # Increment usage count
            cursor.execute('''
                UPDATE feedback_patterns 
                SET usage_count = usage_count + 1 
                WHERE id = ?
            ''', (existing['id'],))
        else:
            # Insert new feedback
            cursor.execute('''
                INSERT INTO feedback_patterns (feedback, category)
                VALUES (?, ?)
            ''', (feedback, category))

        conn.commit()
        conn.close()

    def get_common_feedback(self, limit: int = 10) -> List[Dict]:
        """Get most commonly used feedback"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM feedback_patterns 
            ORDER BY usage_count DESC 
            LIMIT ?
        ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    # Statistics
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()

        stats = {}

        # Total sent emails
        cursor.execute('SELECT COUNT(*) as count FROM email_history')
        stats['total_sent'] = cursor.fetchone()['count']

        # Total drafts
        cursor.execute('SELECT COUNT(*) as count FROM drafts')
        stats['total_drafts'] = cursor.fetchone()['count']

        # Total templates
        cursor.execute('SELECT COUNT(*) as count FROM templates')
        stats['total_templates'] = cursor.fetchone()['count']

        # Average generation count
        cursor.execute(
            'SELECT AVG(generation_count) as avg FROM email_history')
        stats['avg_generations'] = round(cursor.fetchone()['avg'] or 0, 2)

        # Most used feedback
        cursor.execute('''
            SELECT feedback, usage_count 
            FROM feedback_patterns 
            ORDER BY usage_count DESC 
            LIMIT 5
        ''')
        stats['top_feedback'] = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return stats


# Create default templates
def initialize_default_templates():
    """Initialize database with default email templates"""
    db = EmailDatabase()

    default_templates = [
        {
            'name': 'Job Application',
            'category': 'Professional',
            'description': 'Apply for a job position',
            'recipient_placeholder': 'Hiring Manager',
            'subject_template': 'Application for [Position Name]',
            'context_template': 'I am applying for the [Position Name] role at [Company Name]. I have [X years] of experience in [Field] and am excited about this opportunity.'
        },
        {
            'name': 'Business Collaboration',
            'category': 'Business',
            'description': 'Request business partnership or collaboration',
            'recipient_placeholder': 'Company CEO/Director',
            'subject_template': 'Collaboration Opportunity with [Your Company]',
            'context_template': '[Your Company] wants to collaborate with [Their Company] on [Project/Area]. We specialize in [Your Expertise].'
        },
        {
            'name': 'Meeting Request',
            'category': 'Professional',
            'description': 'Request a meeting with someone',
            'recipient_placeholder': 'Contact Name',
            'subject_template': 'Meeting Request - [Topic]',
            'context_template': 'I would like to schedule a meeting to discuss [Topic]. I am available [Days/Times].'
        },
        {
            'name': 'Follow-up Email',
            'category': 'Business',
            'description': 'Follow up on previous communication',
            'recipient_placeholder': 'Contact Name',
            'subject_template': 'Following up on [Previous Topic]',
            'context_template': 'I wanted to follow up on our previous conversation about [Topic]. I am interested in [Next Steps].'
        },
        {
            'name': 'Thank You Note',
            'category': 'Personal',
            'description': 'Send a thank you message',
            'recipient_placeholder': 'Contact Name',
            'subject_template': 'Thank You - [Reason]',
            'context_template': 'Thank you for [What they did]. I really appreciate [Specific aspect].'
        },
        {
            'name': 'Introduction Email',
            'category': 'Networking',
            'description': 'Introduce yourself to someone new',
            'recipient_placeholder': 'Contact Name',
            'subject_template': 'Introduction - [Your Name]',
            'context_template': 'My name is [Your Name] and I am a [Your Role] at [Your Company]. I would like to connect regarding [Reason].'
        }
    ]

    # Check if templates already exist
    existing_templates = db.get_templates()
    if len(existing_templates) == 0:
        for template in default_templates:
            db.save_template(**template)
        print(f"✅ Initialized {len(default_templates)} default templates")
    else:
        print(f"ℹ️ Database already has {len(existing_templates)} templates")


if __name__ == "__main__":
    # Initialize database and default templates
    print("Initializing EmailBot Database...")
    db = EmailDatabase()
    initialize_default_templates()

    # Show statistics
    stats = db.get_statistics()
    print("\n📊 Database Statistics:")
    print(f"  Total Sent: {stats['total_sent']}")
    print(f"  Total Drafts: {stats['total_drafts']}")
    print(f"  Total Templates: {stats['total_templates']}")
    print(f"  Avg Generations: {stats['avg_generations']}")
    print("\n✅ Database ready!")
