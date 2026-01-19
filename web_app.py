from flask import Flask, render_template, request, jsonify, session
from tools.email_generator import generate_email, memory
from tools.email_tool import send_email_langchain_tool
from config.database import EmailDatabase, initialize_default_templates
from werkzeug.utils import secure_filename
import secrets
import os
import time

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Configure upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt', 'jpg',
                      'jpeg', 'png', 'gif', 'zip', 'csv', 'xlsx', 'xls'}
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB limit

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize database
db = EmailDatabase()
initialize_default_templates()


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    """Generate email based on user input"""
    try:
        data = request.json
        recipient = data.get('recipient', '')
        subject = data.get('subject', '')
        context = data.get('context', '')
        draft_id = data.get('draft_id')  # Optional: load from draft

        if not recipient or not subject or not context:
            return jsonify({'error': 'All fields are required'}), 400

        # Generate email
        email_draft = generate_email(recipient, subject, context)

        # Store in session
        session['recipient'] = recipient
        session['subject'] = subject
        session['context'] = context
        session['email_draft'] = email_draft

        # Save as draft in database
        if draft_id:
            # Update existing draft
            db.update_draft(
                draft_id,
                body=email_draft,
                generation_count=memory.generation_count,
                feedback_history=memory.feedback_history
            )
            session['draft_id'] = draft_id
        else:
            # Create new draft
            draft_id = db.save_draft(
                recipient_name=recipient,
                subject=subject,
                context=context,
                body=email_draft,
                generation_count=memory.generation_count,
                feedback_history=memory.feedback_history
            )
            session['draft_id'] = draft_id

        return jsonify({
            'success': True,
            'email': email_draft,
            'generation_count': memory.generation_count,
            'feedback_history': memory.feedback_history,
            'draft_id': draft_id
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/regenerate', methods=['POST'])
def regenerate():
    """Regenerate email with feedback"""
    try:
        data = request.json
        feedback = data.get('feedback', '')

        if not feedback:
            return jsonify({'error': 'Feedback is required'}), 400

        # Add feedback to memory
        memory.add_feedback(feedback)

        # Record feedback pattern for learning
        db.record_feedback(feedback)

        # Get stored data from session
        recipient = session.get('recipient')
        subject = session.get('subject')
        context = session.get('context')
        draft_id = session.get('draft_id')

        if not recipient or not subject or not context:
            return jsonify({'error': 'Session expired. Please start over.'}), 400

        # Regenerate email
        email_draft = generate_email(recipient, subject, context)

        # Update session and draft
        session['email_draft'] = email_draft

        if draft_id:
            db.update_draft(
                draft_id,
                body=email_draft,
                generation_count=memory.generation_count,
                feedback_history=memory.feedback_history
            )

        return jsonify({
            'success': True,
            'email': email_draft,
            'generation_count': memory.generation_count,
            'feedback_history': memory.feedback_history
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/upload', methods=['POST'])
def upload_files():
    """Upload files for email attachments"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400

        files = request.files.getlist('files')
        uploaded_files = []

        for file in files:
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to avoid filename conflicts
                timestamp = str(int(time.time() * 1000))
                unique_filename = f"{timestamp}_{filename}"
                filepath = os.path.join(
                    app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)
                uploaded_files.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size': os.path.getsize(filepath)
                })

        # Store in session
        session['attachments'] = [f['filepath'] for f in uploaded_files]

        return jsonify({
            'success': True,
            'files': uploaded_files
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/send', methods=['POST'])
def send():
    """Send the email with optional attachments"""
    try:
        data = request.json
        recipient_email = data.get('recipient_email')

        # Get stored data from session
        recipient = session.get('recipient')
        subject = session.get('subject')
        context = session.get('context')
        email_draft = session.get('email_draft')
        draft_id = session.get('draft_id')
        attachments = session.get('attachments', [])

        if not recipient_email or not subject or not email_draft:
            return jsonify({'error': 'Missing email data'}), 400

        # Send email using LangChain tool
        result = send_email_langchain_tool.invoke({
            "recipient_email": recipient_email,
            "subject": subject,
            "body": email_draft,
            "confirmed": True,
            "attachments": attachments if attachments else None
        })

        # Save to email history
        db.save_sent_email(
            recipient_name=recipient,
            recipient_email=recipient_email,
            subject=subject,
            context=context,
            body=email_draft,
            generation_count=memory.generation_count,
            feedback_used=memory.feedback_history
        )

        # Delete draft if exists
        if draft_id:
            db.delete_draft(draft_id)

        # Clean up uploaded files
        for filepath in attachments:
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except Exception as e:
                print(f"Failed to delete file {filepath}: {e}")

        # Clear memory after successful send
        memory.clear()
        session.pop('attachments', None)

        return jsonify({
            'success': True,
            'message': result
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/clear', methods=['POST'])
def clear():
    """Clear memory and start fresh"""
    try:
        # Clean up uploaded files
        attachments = session.get('attachments', [])
        for filepath in attachments:
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except Exception as e:
                print(f"Failed to delete file {filepath}: {e}")

        memory.clear()
        session.clear()

        return jsonify({
            'success': True,
            'message': 'Memory cleared successfully'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/status', methods=['GET'])
def status():
    """Get current memory status"""
    return jsonify({
        'generation_count': memory.generation_count,
        'feedback_history': memory.feedback_history
    })


# ============= NEW DATABASE ROUTES =============

@app.route('/history', methods=['GET'])
def get_history():
    """Get email history with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        search = request.args.get('search', '')

        offset = (page - 1) * limit

        if search:
            emails = db.search_email_history(search)
        else:
            emails = db.get_email_history(limit=limit, offset=offset)

        return jsonify({
            'success': True,
            'emails': emails,
            'page': page,
            'limit': limit
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/history/<int:email_id>', methods=['GET'])
def get_email_detail(email_id):
    """Get specific email details"""
    try:
        email = db.get_email_by_id(email_id)

        if email:
            return jsonify({
                'success': True,
                'email': email
            })
        else:
            return jsonify({'error': 'Email not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/history/<int:email_id>', methods=['DELETE'])
def delete_email(email_id):
    """Delete email from history"""
    try:
        success = db.delete_email_history(email_id)

        if success:
            return jsonify({'success': True, 'message': 'Email deleted'})
        else:
            return jsonify({'error': 'Email not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/drafts', methods=['GET'])
def get_drafts():
    """Get all drafts"""
    try:
        drafts = db.get_drafts(limit=50)

        return jsonify({
            'success': True,
            'drafts': drafts
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/drafts/<int:draft_id>', methods=['GET'])
def load_draft(draft_id):
    """Load a specific draft"""
    try:
        draft = db.get_draft_by_id(draft_id)

        if draft:
            # Load draft into session
            session['recipient'] = draft['recipient_name']
            session['subject'] = draft['subject']
            session['context'] = draft['context']
            session['email_draft'] = draft['body'] or ''
            session['draft_id'] = draft_id

            # Restore feedback history if exists
            import json
            if draft['feedback_history']:
                feedback_list = json.loads(draft['feedback_history'])
                memory.feedback_history = feedback_list
                memory.generation_count = draft['generation_count']

            return jsonify({
                'success': True,
                'draft': draft
            })
        else:
            return jsonify({'error': 'Draft not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/drafts/<int:draft_id>', methods=['DELETE'])
def delete_draft_route(draft_id):
    """Delete a draft"""
    try:
        success = db.delete_draft(draft_id)

        if success:
            return jsonify({'success': True, 'message': 'Draft deleted'})
        else:
            return jsonify({'error': 'Draft not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/templates', methods=['GET'])
def get_templates():
    """Get all templates"""
    try:
        category = request.args.get('category')
        templates = db.get_templates(category=category)

        return jsonify({
            'success': True,
            'templates': templates
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/templates/<int:template_id>', methods=['GET'])
def load_template(template_id):
    """Load a template"""
    try:
        template = db.get_template_by_id(template_id)

        if template:
            # Increment usage counter
            db.increment_template_usage(template_id)

            return jsonify({
                'success': True,
                'template': template
            })
        else:
            return jsonify({'error': 'Template not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/templates', methods=['POST'])
def create_template():
    """Create a new template"""
    try:
        data = request.json

        template_id = db.save_template(
            name=data['name'],
            category=data['category'],
            subject_template=data['subject_template'],
            context_template=data['context_template'],
            description=data.get('description'),
            recipient_placeholder=data.get(
                'recipient_placeholder', 'Recipient')
        )

        if template_id > 0:
            return jsonify({
                'success': True,
                'template_id': template_id,
                'message': 'Template created successfully'
            })
        else:
            return jsonify({'error': 'Template name already exists'}), 400

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/templates/<int:template_id>', methods=['DELETE'])
def delete_template(template_id):
    """Delete a template"""
    try:
        success = db.delete_template(template_id)

        if success:
            return jsonify({'success': True, 'message': 'Template deleted'})
        else:
            return jsonify({'error': 'Template not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    try:
        stats = db.get_statistics()

        return jsonify({
            'success': True,
            'stats': stats
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/feedback/common', methods=['GET'])
def get_common_feedback():
    """Get commonly used feedback for suggestions"""
    try:
        limit = request.args.get('limit', 10, type=int)
        feedback = db.get_common_feedback(limit=limit)

        return jsonify({
            'success': True,
            'feedback': feedback
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🌐 EmailBot Web UI Starting...")
    print("=" * 60)
    print("\n📱 Open your browser and go to: http://localhost:5000")
    print("\n💡 Press Ctrl+C to stop the server\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
