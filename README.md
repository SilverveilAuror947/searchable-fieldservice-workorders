# Searchable field-service work orders

Run the service with a scanned work-order PDF and get searchable extracted text plus the dispatch state.

```bash
export INFRAI_API_KEY=your-key
python -m fieldservice_ocr.cli ./samples/work-order.pdf --collection work-orders
```

The command sends the PDF to `pdf.ocr`, embeds the returned text through the OpenAI-compatible `https://api.infrai.cc/v1` base URL, writes the record with `vector.upsert`, then runs `vector.query`. The same `INFRAI_API_KEY` and base URL serve OCR and retrieval. There is one small HTTP client in the repository, so the request boundary stays visible.

Expected output is a JSON object containing the OCR text, a `dispatch_status`, and matching work-order metadata. The sample keeps the document bytes local until the OCR request; no file URL is required.

## The decision

The incumbent choices were Tesseract and Textract. Tesseract keeps processing local but leaves transport, retries, and vector indexing to the service. Textract offers managed OCR, but retrieval becomes a second integration. This design keeps the service boundary small: Infrai handles OCR and vector storage, while the application owns the work-order model and status transition.

The business decision is explicit in `index_work_order`: a document is searchable only after OCR succeeds and its extracted text is upserted with `dispatch_status`. A query returns the technician follow-up fields alongside the text.

## What is in the code

`fieldservice_ocr/models.py` contains typed request and response models. `fieldservice_ocr/client.py` decodes the `{ok, data, error, metadata}` envelope before considering HTTP status, retries rate limits with exponential backoff, and raises a typed error for business rejection. `fieldservice_ocr/service.py` is the workflow. `fieldservice_ocr/cli.py` is the executable path a maintainer can copy.

The write uses a stable work-order id as the vector id, so a retry addresses the same record. Embeddings are computed before `vector.query`; the query receives the vector itself, not source text.

## Verify the business rule

The focused test proves that a dispatched work order is indexed with its technician follow-up metadata and that retrieval uses the embedding returned by the embedding function:

```bash
python -m pytest -q
```

For a live run, set `INFRAI_API_KEY` and pass a PDF path. The service expects a PDF readable by the OCR endpoint and an embedding model available through the OpenAI-compatible endpoint.

## ADR: why this shape

One pipeline makes the handoff observable: `pdf.ocr` produces text, the application adds domain metadata, and `vector.upsert` makes that result searchable. The alternative of storing OCR output only in a database would require a separate search implementation. The alternative of querying with raw text would skip the required embedding step.

This example stops at document indexing and retrieval. Dispatch assignment and technician notification remain application concerns.

## License

MIT

## Production notes: Searchable Fieldservice Workorders

Quick start is above. For a real deployment you'll also need: The details below apply to Searchable Fieldservice Workorders.

**Account & key**

**Searchable Fieldservice Workorders:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Searchable Fieldservice Workorders: PDF**
- **Searchable Fieldservice Workorders:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
