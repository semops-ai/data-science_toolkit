"""
Command Line Interface for the Data Science Toolkit.
"""

import typer
from typing import Optional
from pathlib import Path
from rich.console import Console
from rich.table import Table

from .core.config import load_config
from .core.logging import setup_logging
from .core.database import DatabaseManager
from .data.profiler import DataProfiler

app = typer.Typer(name="ds-toolkit", help="Data Science Toolkit CLI")
console = Console()


@app.command()
def init(
    env_file: Optional[str] = typer.Option(None, "--env-file", "-e", help="Path to .env file")
):
    """Initialize the Data Science Toolkit."""
    console.print("🚀 Initializing Data Science Toolkit...", style="bold green")
    
    # Load configuration
    config = load_config(env_file)
    setup_logging(config.log_level)
    
    # Test database connection
    db = DatabaseManager(config)
    if db.test_connection():
        console.print("✅ Database connection successful", style="green")
    else:
        console.print("❌ Database connection failed", style="red")
        raise typer.Exit(1)
    
    console.print("✅ Data Science Toolkit initialized successfully!", style="bold green")


@app.command()
def profile(
    file_path: str = typer.Argument(..., help="Path to data file to profile"),
    output_dir: Optional[str] = typer.Option("./outputs/profiles", "--output", "-o", help="Output directory for reports"),
    report_title: Optional[str] = typer.Option(None, "--title", "-t", help="Report title"),
):
    """Profile a dataset and generate comprehensive report."""
    console.print(f"📊 Profiling dataset: {file_path}", style="bold blue")
    
    # Initialize profiler
    profiler = DataProfiler()
    
    # Profile the data
    try:
        profile_report = profiler.profile_file(file_path, title=report_title)
        
        # Save report
        output_path = Path(output_dir) / f"{Path(file_path).stem}_profile.html"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        profile_report.to_file(str(output_path))
        
        console.print(f"✅ Profile report saved to: {output_path}", style="green")
        
    except Exception as e:
        console.print(f"❌ Profiling failed: {e}", style="red")
        raise typer.Exit(1)


@app.command()
def db_tables():
    """List all tables in the database."""
    console.print("📋 Fetching database tables...", style="bold blue")
    
    config = load_config()
    db = DatabaseManager(config)
    
    try:
        tables = db.get_tables_list()
        
        if not tables:
            console.print("No tables found in database", style="yellow")
            return
        
        table = Table(title="Database Tables")
        table.add_column("Table Name", style="cyan")
        
        for table_name in tables:
            table.add_row(table_name)
        
        console.print(table)
        
    except Exception as e:
        console.print(f"❌ Failed to fetch tables: {e}", style="red")
        raise typer.Exit(1)


@app.command()
def db_info(
    table_name: str = typer.Argument(..., help="Name of the table to inspect"),
):
    """Get information about a specific table."""
    console.print(f"🔍 Inspecting table: {table_name}", style="bold blue")
    
    config = load_config()
    db = DatabaseManager(config)
    
    try:
        if not db.table_exists(table_name):
            console.print(f"❌ Table '{table_name}' does not exist", style="red")
            raise typer.Exit(1)
        
        info = db.get_table_info(table_name)
        
        table = Table(title=f"Table: {table_name}")
        table.add_column("Column", style="cyan")
        table.add_column("Type", style="green")
        table.add_column("Nullable", style="yellow")
        table.add_column("Default", style="magenta")
        
        for _, row in info.iterrows():
            table.add_row(
                row['column_name'],
                row['data_type'],
                str(row['is_nullable']),
                str(row['column_default'] or '')
            )
        
        console.print(table)
        
    except Exception as e:
        console.print(f"❌ Failed to get table info: {e}", style="red")
        raise typer.Exit(1)


@app.command()
def version():
    """Show toolkit version."""
    from . import __version__
    console.print(f"Data Science Toolkit v{__version__}", style="bold green")


def main():
    """Main CLI entry point."""
    app()


if __name__ == "__main__":
    main()