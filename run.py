import os
from app import create_app, db
from app.models import User, LegalSection

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Provides a shell context for 'flask shell'."""
    return {'db': db, 'User': User, 'LegalSection': LegalSection}

@app.cli.command("seed")
def seed_db():
    """Seeds the database with sample legal data."""
    print("Seeding database...")
    
    # Clear existing data
    LegalSection.query.delete()

    # Sample IPC Sections
    sections = [
        LegalSection(
            name="IPC Section 302",
            title="Punishment for murder",
            summary="Whoever commits murder shall be punished with death, or imprisonment for life, and shall also be liable to fine.",
            penalties="Death or Imprisonment for life, and fine.",
            category="IPC",
            example_scenario="A person intentionally striking another with a lethal weapon, resulting in their death."
        ),
        LegalSection(
            name="IPC Section 379",
            title="Punishment for theft",
            summary="Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
            penalties="Imprisonment up to 3 years, or fine, or both.",
            category="IPC",
            example_scenario="Taking someone's wallet from their bag without their permission."
        ),
        LegalSection(
            name="IT Act Section 66",
            title="Computer related offences",
            summary="If any person, dishonestly or fraudulently, does any act referred to in section 43, he shall be punishable with imprisonment for a term which may extend to three years or with fine which may extend to five lakh rupees or with both.",
            penalties="Imprisonment up to 3 years, or fine up to 5 lakhs, or both.",
            category="IT Act",
            example_scenario="Hacking into someone's email account to steal data."
        )
    ]
    
    db.session.bulk_save_objects(sections)
    db.session.commit()
    print("Database seeded successfully.")

if __name__ == '__main__':
    app.run(debug=True)