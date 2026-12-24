"""Módulo de operaciones PDF usando pypdf y Pillow."""

import os
import tempfile
from typing import Dict, List, Optional, Tuple
from pypdf import PdfReader, PdfWriter


def _safe_write_pdf(writer: PdfWriter, output_pdf: str) -> None:
    """Escribe el PDF a un archivo temporal en el mismo directorio y reemplaza el destino de forma segura."""
    out_dir = os.path.dirname(os.path.abspath(output_pdf)) or "."
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(suffix=".pdf", dir=out_dir)
    try:
        with os.fdopen(fd, "wb") as f:
            writer.write(f)
        os.replace(tmp_path, output_pdf)
    except Exception:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def get_pdf_info(pdf_path: str) -> Dict[str, object]:
    """Obtiene información básica de un archivo PDF (páginas, tamaño y metadatos)."""
    if not pdf_path or not os.path.exists(pdf_path):
        raise ValueError("El archivo PDF seleccionado no existe.")

    reader = PdfReader(pdf_path)
    meta = reader.metadata or {}
    size_bytes = os.path.getsize(pdf_path)

    return {
        "num_pages": len(reader.pages),
        "size_bytes": size_bytes,
        "metadata": {
            "title": str(meta.get("/Title", "") or ""),
            "author": str(meta.get("/Author", "") or ""),
            "subject": str(meta.get("/Subject", "") or ""),
            "keywords": str(meta.get("/Keywords", "") or ""),
        },
    }


def format_size(size_bytes: int) -> str:
    """Formatea un tamaño en bytes a una cadena legible (B, KB, MB)."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def parse_pages(pages_str: str, preserve_order: bool = False) -> List[int]:
    """
    Convierte una cadena de páginas (p. ej. '1,3,5-7') en una lista de enteros (base 1).

    Si preserve_order es False, elimina duplicados y ordena de menor a mayor.
    Si preserve_order es True, mantiene el orden exacto ingresado por el usuario.
    """
    if not pages_str or not pages_str.strip():
        raise ValueError("Por favor, especifique las páginas.")

    pages: List[int] = []
    cleaned = pages_str.replace(" ", "")
    for part in cleaned.split(","):
        if not part:
            continue
        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2:
                raise ValueError(
                    f"Rango no válido '{part}'. Use el formato inicio-fin (p. ej., 5-7)."
                )
            try:
                start, end = int(bounds[0]), int(bounds[1])
            except ValueError as exc:
                raise ValueError(
                    "Formato de página no válido. Use números, comas y rangos (p. ej., 1,3,5-7)."
                ) from exc
            if start <= 0 or end <= 0:
                raise ValueError("Los números de página deben ser mayores que 0.")
            if start <= end:
                pages.extend(range(start, end + 1))
            elif preserve_order:
                pages.extend(range(start, end - 1, -1))
            else:
                raise ValueError(f"Rango invertido '{part}': el inicio debe ser menor o igual al fin.")
        else:
            try:
                page_num = int(part)
            except ValueError as exc:
                raise ValueError(
                    "Formato de página no válido. Use números, comas y rangos (p. ej., 1,3,5-7)."
                ) from exc
            if page_num <= 0:
                raise ValueError("Los números de página deben ser mayores que 0.")
            pages.append(page_num)

    if not pages:
        raise ValueError("No se especificaron páginas válidas.")

    if preserve_order:
        return pages
    return sorted(set(pages))


def extract_pages(input_pdf: str, output_pdf: str, pages_str: str) -> Tuple[int, List[int]]:
    """
    Extrae las páginas especificadas de un PDF y las guarda en output_pdf.
    Retorna (cantidad_extraida, paginas_omitidas).
    """
    pages = parse_pages(pages_str, preserve_order=False)
    reader = PdfReader(input_pdf)
    total = len(reader.pages)
    writer = PdfWriter()

    skipped: List[int] = []
    extracted = 0
    for page_num in pages:
        if page_num < 1 or page_num > total:
            skipped.append(page_num)
            continue
        writer.add_page(reader.pages[page_num - 1])
        extracted += 1

    if extracted == 0:
        raise ValueError(
            f"Ninguna de las páginas indicadas existe en el documento (total: {total} páginas)."
        )

    _safe_write_pdf(writer, output_pdf)

    return extracted, skipped


def merge_pdfs(input_pdfs: List[str], output_pdf: str) -> int:
    """
    Une dos o más archivos PDF en el orden proporcionado.
    Retorna el número total de páginas del PDF resultante.
    """
    if len(input_pdfs) < 2:
        raise ValueError("Seleccione al menos 2 archivos PDF para unir.")

    for path in input_pdfs:
        if not os.path.exists(path):
            raise ValueError(f"El archivo no existe: {path}")

    writer = PdfWriter()
    for path in input_pdfs:
        writer.append(path)

    total_pages = len(writer.pages)
    _safe_write_pdf(writer, output_pdf)

    return total_pages


def delete_pages(input_pdf: str, output_pdf: str, pages_str: str) -> Tuple[int, int, List[int]]:
    """
    Elimina las páginas especificadas de un PDF y guarda el resultado en output_pdf.
    Retorna (paginas_eliminadas, paginas_restantes, paginas_omitidas).
    """
    pages_to_delete = set(parse_pages(pages_str, preserve_order=False))
    reader = PdfReader(input_pdf)
    total = len(reader.pages)

    invalid_pages = sorted(p for p in pages_to_delete if p < 1 or p > total)
    valid_deletes = {p for p in pages_to_delete if 1 <= p <= total}

    if not valid_deletes:
        raise ValueError(
            f"Ninguna de las páginas indicadas existe en el documento (total: {total} páginas)."
        )
    if len(valid_deletes) >= total:
        raise ValueError("No se pueden eliminar todas las páginas del documento.")

    writer = PdfWriter()
    for idx in range(total):
        page_num = idx + 1
        if page_num not in valid_deletes:
            writer.add_page(reader.pages[idx])

    _safe_write_pdf(writer, output_pdf)

    return len(valid_deletes), total - len(valid_deletes), invalid_pages


def compress_pdf(input_pdf: str, output_pdf: str, level: str = "media") -> Tuple[int, int]:
    """
    Comprime un archivo PDF con el nivel especificado: 'basica', 'media' o 'alta'.
    Retorna (tamaño_original_bytes, tamaño_final_bytes).
    """
    if level not in ("basica", "media", "alta"):
        raise ValueError("Nivel de compresión no válido. Use 'basica', 'media' o 'alta'.")

    original_size = os.path.getsize(input_pdf)
    writer = PdfWriter(clone_from=input_pdf)

    # Optimización de imágenes embebidas para niveles media y alta
    if level in ("media", "alta") and HAS_PIL:
        quality = 70 if level == "media" else 40
        max_dim = 1600 if level == "media" else 1000

        for page in writer.pages:
            try:
                images = list(page.images)
            except Exception:
                continue

            for img_file in images:
                try:
                    pil_img = img_file.image
                    if pil_img is None:
                        continue

                    # Solo recomprimir imágenes sin transparencia compleja
                    if pil_img.mode in ("RGBA", "LA") or (
                        pil_img.mode == "P" and "transparency" in pil_img.info
                    ):
                        continue

                    if pil_img.mode not in ("RGB", "L"):
                        pil_img = pil_img.convert("RGB")

                    width, height = pil_img.size
                    if max(width, height) > max_dim:
                        pil_img = pil_img.copy()
                        pil_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

                    img_file.replace(pil_img, quality=quality)
                except Exception:
                    # Si una imagen específica no puede recomprimirse, continuar con el resto
                    continue

    # Compresión de flujos de contenido (sin pérdida)
    for page in writer.pages:
        try:
            page.compress_content_streams(level=9)
        except Exception:
            continue

    # Eliminar objetos duplicados y huérfanos
    writer.compress_identical_objects(remove_identicals=True, remove_orphans=True)

    _safe_write_pdf(writer, output_pdf)

    final_size = os.path.getsize(output_pdf)
    return original_size, final_size


def rotate_pages(
    input_pdf: str,
    output_pdf: str,
    angle: int,
    pages_str: Optional[str] = None,
) -> Tuple[int, List[int]]:
    """
    Rota las páginas especificadas (o todas si pages_str está vacío) en sentido horario.
    angle debe ser 90, 180 o 270.
    Retorna (cantidad_rotada, paginas_omitidas).
    """
    if angle not in (90, 180, 270):
        raise ValueError("El ángulo de rotación debe ser 90, 180 o 270 grados.")

    reader = PdfReader(input_pdf)
    total = len(reader.pages)

    if pages_str and pages_str.strip():
        target_pages = set(parse_pages(pages_str, preserve_order=False))
        skipped = sorted(p for p in target_pages if p < 1 or p > total)
        valid_targets = {p for p in target_pages if 1 <= p <= total}
        if not valid_targets:
            raise ValueError(
                f"Ninguna de las páginas indicadas existe en el documento (total: {total} páginas)."
            )
    else:
        valid_targets = set(range(1, total + 1))
        skipped = []

    writer = PdfWriter()
    for idx in range(total):
        page = reader.pages[idx]
        if (idx + 1) in valid_targets:
            page.rotate(angle)
        writer.add_page(page)

    _safe_write_pdf(writer, output_pdf)

    return len(valid_targets), skipped


def reorder_pages(input_pdf: str, output_pdf: str, order_str: str) -> int:
    """
    Reordena las páginas de un PDF según el orden indicado (p. ej. '3,1,2,4-6').
    Retorna la cantidad de páginas del PDF resultante.
    """
    order = parse_pages(order_str, preserve_order=True)
    reader = PdfReader(input_pdf)
    total = len(reader.pages)

    invalid = [p for p in order if p < 1 or p > total]
    if invalid:
        raise ValueError(
            f"Las siguientes páginas están fuera de rango (1-{total}): {', '.join(map(str, invalid))}."
        )

    writer = PdfWriter()
    for page_num in order:
        writer.add_page(reader.pages[page_num - 1])

    _safe_write_pdf(writer, output_pdf)

    return len(order)


def update_metadata(
    input_pdf: str,
    output_pdf: str,
    title: str = "",
    author: str = "",
    subject: str = "",
    keywords: str = "",
) -> None:
    """Actualiza los metadatos de un archivo PDF y guarda el resultado en output_pdf."""
    writer = PdfWriter(clone_from=input_pdf)
    metadata = {
        "/Title": title.strip(),
        "/Author": author.strip(),
        "/Subject": subject.strip(),
        "/Keywords": keywords.strip(),
    }
    writer.add_metadata(metadata)

    _safe_write_pdf(writer, output_pdf)
