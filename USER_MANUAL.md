# Smart Auto Margin Fixer — User Manual

## 1. Overview

Smart Auto Margin Fixer is a tool for turning messy, inconsistent documents into a single, printer-ready PDF with consistent margins and centering. It is optimized for:

- Multi-page PDFs (including scanned pages)
- Word documents (`.doc`, `.docx`)
- Excel workbooks (`.xls`, `.xlsx`)

The app:

- Analyzes each page (orientation, scanned vs digital, table density for spreadsheets)
- Automatically chooses scale and position so content fits your chosen paper size
- Applies margin offsets and optional printer calibration nudges
- Exports a single `print_ready_output.pdf` ready to send to your printer

The app runs as a web interface using Streamlit and is viewed in your web browser.

## 2. System Requirements

- **Operating system**: Windows
- **Python**: 3.10+ recommended
- **Python packages** (installed via `requirements.txt`):
  - `streamlit`
  - `pypdf`
  - `python-docx`
  - `openpyxl`
  - `reportlab`
- A modern web browser (Chrome, Edge, Firefox, etc.).

## 3. Installation

1. Open a terminal and go to the project folder:

   ```bash
   cd C:\Users\SCIANIDE\Documents\trae_projects\smart_auto_margin_fixer
   ```

2. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## 4. Starting the Application

From the project root, run:

```bash
python -m streamlit run auto_margin_app/app.py
```

After a few seconds, you should see output like:

```text
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
```

Then open `http://localhost:8501` in your browser.

Keep this terminal window open while you use the app. Closing it stops the server.

## 5. Main Screen Layout

The UI has two main areas:

- Sidebar (left): All configuration controls
- Main content (center/right): upload area, run button, analysis dashboard, preview and export panels

### 5.1 Sidebar Sections

#### Paper And Scaling

- **Target Paper Size**
  - Dropdown list (e.g., *Legal (Default)*, *Letter*, *A4*).
  - Uses standard PDF point sizes (e.g., Letter = 612 × 792 pts).
- **Width (points)** / **Height (points)**
  - Numeric inputs used to override the default size.
  - Unit: points (1 inch = 72 points).

#### Behavior Flags

- **Auto Orientation Detection**
  - On: App chooses portrait/landscape per page based on content and table heuristics.
  - Off: App respects your paper size orientation as-is.
- **Force Equal Margins Mode**
  - On: Applies symmetric horizontal offsets.
  - Off: Left and right offsets are applied asymmetrically.
- **Enable Calibration Wizard**
  - On: Shows sliders for printer calibration (horizontal/vertical nudge).

#### Margin Offsets

- **Left/Inner Offset (pts)**
- **Right/Outer Offset (pts)**
- **Vertical Offset (pts)**

All are in points. Positive values move content towards the center of the page; negative values move it towards the edge.

#### Calibration Wizard (optional)

Visible only when enabled:

- **Printer Horizontal Nudge (pts)**
- **Printer Vertical Nudge (pts)**

Used to compensate for printers that mechanically shift the image up/down/left/right.

## 6. Uploading Documents

In the main pane, under **Upload Documents**:

- Click in the upload area or drag files onto it.
- Supported file types:
  - PDF: `.pdf`
  - Word: `.doc`, `.docx`
  - Excel: `.xls`, `.xlsx`
- You can upload multiple files at once; they will be concatenated into a single output PDF.

Internally:

- `.pdf` files are used directly.
- `.doc` / `.docx` are converted to a simple text-based PDF.
- `.xls` / `.xlsx` are converted to a table-like text PDF (rows rendered as text lines).

## 7. Running the Margin Fixer

Once you have uploaded at least one document:

1. Click **Run Smart Auto Margin Fixer**.
2. The app shows a spinner: “Analyzing and normalizing documents…”.
3. When complete, several sections appear:
   - Analysis Dashboard
   - Preview And Sanity Checks
   - Export Section

If no suitable pages were processed (e.g., unsupported or empty files), you will see a warning message in the Export section.

## 8. Analysis Dashboard

The Analysis Dashboard gives an overview of all processed pages.

### 8.1 Summary Metrics

- **Total Pages**: Total pages across all converted documents.
- **Scanned Pages**: Pages with very little extractable text.
- **Table-heavy Pages**: Pages detected as containing dense tables.
- **Overflow Risk Pages**: Pages with original dimensions larger than a baseline.

### 8.2 Per-page Details

For each page you see:

- File name
- Page number
- Orientation (portrait/landscape)
- Scanned flag
- Table-heavy flag
- Overflow risk
- Scale factor
- Target width/height (points)
- X/Y offsets used to position the content

Use this section to verify that the app is treating pages as expected (for example, spreadsheet pages marked as table-heavy and often landscape).

## 9. Preview Section

The **Preview And Sanity Checks** section shows:

- The chosen target paper size and dimensions
- The margin offsets currently applied

If a normalized PDF was generated:

- You see an **Open Preview PDF** button that downloads `preview.pdf`.

If no PDF is available:

- You see an informational message explaining that only textual preview is available and that you must upload at least one supported document type.

## 10. Exporting the Print-ready PDF

Under **Export Section**:

- If processing succeeded, you will see:
  - **Download print_ready_output.pdf**
    - This is the main output file containing:
      - All pages from all uploaded documents
      - Converted if needed (Word/Excel → PDF)
      - Normalized to your selected paper size and margins

- Below that is the **Print Settings Panel**, listing recommended print settings.

## 11. Recommended Print Settings

When printing `print_ready_output.pdf`, use:

- **Paper Size**: Exactly the same as chosen in the app.
- **Scale**: `100%` (or “Actual size” / “No scaling”).
- **Do NOT use** “Fit to page” or “Shrink oversized pages”.
- **Center the page** if the printer driver has such an option.

The app already scaled and positioned your content; any extra scaling in the printer driver will undo calibration.

## 12. Internal Workflow (Conceptual)

High-level flow for each uploaded file:

1. **Conversion (if needed)**
   - Word/Excel → PDF using `reportlab`.
2. **Per-page analysis**
   - Dimensions and orientation from PDF mediabox.
   - Text extraction to detect scanned pages.
   - Table heuristics for Excel-derived content.
3. **Layout planning**
   - Choose orientation (auto vs fixed) and compute a target page size.
   - Add internal padding.
   - Compute a scale factor that fits the content without overflowing.
   - Center content, then apply:
     - Margin offsets
     - Printer calibration offsets
4. **PDF rewriting**
   - For each page:
     - Reset page mediabox to target size.
     - Apply scale and translation via a PDF transformation.
   - Write all transformed pages to a single `print_ready_output.pdf`.

## 13. Typical Workflows

### 13.1 Fixing a scanned multi-page PDF

1. Choose a paper size (e.g., Letter).
2. Leave Auto Orientation Detection on.
3. Set margin offsets to zero initially.
4. Upload your scanned multi-page PDF.
5. Click **Run Smart Auto Margin Fixer**.
6. Download `print_ready_output.pdf`.
7. Print with scale 100% and no “fit to page”.

### 13.2 Normalizing mixed Word and Excel documents

1. Choose target paper (e.g., Legal).
2. Enable Auto Orientation Detection.
3. Upload Word (`.doc`/`.docx`) and Excel (`.xls`/`.xlsx`) files.
4. Click **Run Smart Auto Margin Fixer**.
5. Check the Analysis Dashboard (table-heavy pages, orientations).
6. Preview and download the output PDF.
7. Print with the recommended settings.

### 13.3 Compensating for a misaligned printer

1. Enable Calibration Wizard.
2. Print a test run with calibration offsets = 0.
3. Inspect where the content hits on the physical page.
4. Adjust:
   - Printer Horizontal Nudge (pts)
   - Printer Vertical Nudge (pts)
5. Re-run and print until the content lands correctly.

## 14. Troubleshooting

### 14.1 “Service is unavailable.”

- Cause: Streamlit server is not running.
- Fix:
  - Start the app from the project root:

    ```bash
    python -m streamlit run auto_margin_app/app.py
    ```

  - Then open `http://localhost:8501` and refresh.

### 14.2 “No output PDF was generated.”

- Causes:
  - No files uploaded.
  - Unsupported extensions.
  - Files empty or could not be parsed.
- Fix:
  - Upload at least one supported file:
    - `.pdf`, `.doc`, `.docx`, `.xls`, `.xlsx`
  - Check the terminal for any error messages.

### 14.3 Output shifted on printed page

- Cause: Printer drift or misalignment.
- Fix:
  - Use the Calibration Wizard to nudge content horizontally/vertically.

### 14.4 Output too small on paper

- Cause: Double scaling (app scaled; printer also scaled).
- Fix:
  - In the printer dialog:
    - Set scale to 100% or Actual size.
    - Turn off “Fit to page” or “Shrink to fit”.

