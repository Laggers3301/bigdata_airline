from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
import os


class Command(BaseCommand):
    help = "Load parsed_logs table and data from a .sql file into the current database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            dest="path",
            default="logdb.sql",
            help="Path to the SQL file that creates and populates parsed_logs.",
        )

    def handle(self, *args, **options):
        sql_path = options.get("path")
        if not sql_path:
            raise CommandError("Please provide --path to the SQL file.")

        if not os.path.isabs(sql_path):
            sql_path = os.path.join(os.getcwd(), sql_path)

        if not os.path.exists(sql_path):
            raise CommandError(f"SQL file not found: {sql_path}")

        self.stdout.write(self.style.NOTICE(f"Using SQL file: {sql_path}"))

        # Read entire SQL file
        with open(sql_path, "r", encoding="utf-8") as f:
            sql_text = f.read()

        # Split statements by semicolon safely enough for simple files (no procedures)
        # Remove MySQL-specific DELIMITER directives if present
        lines = []
        for line in sql_text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("--"):
                continue
            if stripped.upper().startswith("DELIMITER "):
                # Ignore custom delimiter lines
                continue
            lines.append(line)

        merged = "\n".join(lines)
        # Basic split; suitable for CREATE TABLE + INSERT statements without functions/procedures
        statements = [s.strip() for s in merged.split(";") if s.strip()]

        executed = 0
        with transaction.atomic():
            with connection.cursor() as cursor:
                for stmt in statements:
                    cursor.execute(stmt)
                    executed += 1

        self.stdout.write(self.style.SUCCESS(f"Executed {executed} SQL statements."))

        # Verify row count if table exists
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM parsed_logs")
                count = cursor.fetchone()[0]
            self.stdout.write(self.style.SUCCESS(f"parsed_logs row count: {count}"))
        except Exception as exc:
            self.stdout.write(self.style.WARNING(f"Could not verify parsed_logs count: {exc}"))



