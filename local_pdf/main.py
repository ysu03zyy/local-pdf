import tempfile
from pathlib import Path
from typing import Optional

import typer

from local_pdf import ai_utils, pdf_utils

app = typer.Typer(help="Generate and insert new AI slides into PDFs.")


@app.command()
def add(
    pdf_path: str = typer.Argument(..., help="Path to the source PDF file"),
    after_page: int = typer.Argument(..., help="Insert after this page number (0 for beginning)"),
    prompt: str = typer.Argument(..., help="Text prompt to generate a new slide"),
    output: Optional[str] = typer.Option(None, help="Output path (default: edited_<filename>)"),
    resolution: str = typer.Option("2K", help="Image size sent to image API, e.g. 1K/2K/4K"),
    watermark: bool = typer.Option(True, help="Whether to request provider watermark"),
):
    """Add a newly generated slide page to an existing PDF."""
    try:
        pdf_utils.check_system_dependencies()
    except RuntimeError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    input_path = Path(pdf_path)
    if not input_path.exists():
        typer.echo(f"Error: File {pdf_path} not found.")
        raise typer.Exit(code=1)

    if output is None:
        output = f"edited_{input_path.name}"

    total_pages = pdf_utils.get_page_count(str(input_path))
    if after_page < 0 or after_page > total_pages:
        typer.echo(f"Error: after_page must be between 0 and {total_pages}. Use 0 to insert at the beginning.")
        raise typer.Exit(code=1)

    typer.echo(f"Generating new slide for: {input_path.name}")
    try:
        generated_image, response_text = ai_utils.generate_new_slide(
            user_prompt=prompt,
            resolution=resolution,
            add_watermark=watermark,
        )
    except Exception as e:
        typer.echo(f"Error generating image: {e}")
        raise typer.Exit(code=1)

    if response_text:
        typer.echo(f"Model response: {response_text}")

    temp_pdf_file = tempfile.NamedTemporaryFile(mode="wb", suffix=".pdf", delete=False)
    temp_pdf = temp_pdf_file.name
    temp_pdf_file.close()

    try:
        typer.echo("Converting generated image to PDF page...")
        pdf_utils.rehydrate_image_to_pdf(generated_image, temp_pdf)

        typer.echo("Inserting page into PDF...")
        pdf_utils.insert_page(str(input_path), temp_pdf, after_page, output)
    except Exception as e:
        typer.echo(f"Error creating output PDF: {e}")
        raise typer.Exit(code=1)
    finally:
        temp_path = Path(temp_pdf)
        if temp_path.exists():
            temp_path.unlink()

    typer.echo(f"Done! Saved to {output}")


@app.command()
def version():
    """Show version."""
    typer.echo("local-pdf v0.1.0")


if __name__ == "__main__":
    app()
