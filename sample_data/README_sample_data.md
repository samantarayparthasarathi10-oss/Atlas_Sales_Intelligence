# Atlas Sales Intelligence Assistant - Sample Files

## Northstar Systems | End-Course Assessment Project 1

The files in this folder are fictional training inputs for the Atlas Sales Intelligence Assistant assessment. They are designed to be used together.

| File | Use |
|---|---|
| `sales_data.csv` | Structured sales calculations using pandas. |
| `product_information.pdf` | RAG retrieval for products, warranties, returns, delivery, and sales definitions. |

## `sales_data.csv` schema

- `sale_id`: unique sale record ID
- `date`: transaction date (`YYYY-MM-DD`)
- `product`: product sold
- `category`: product group
- `region`: sales region (`North`, `South`, `East`, `West`)
- `quantity`: units sold on that record
- `unit_price`: price per unit in Indian rupees (INR)
- `revenue`: gross sales value in INR (`quantity * unit_price`)

**Scope:** 84 rows spanning August-October 2026. One row is a sales record for one product, not a unique customer. Product/region rankings should use the **sum of revenue** unless a question explicitly asks for units or transaction count. Gross revenue is not profit. The PDF does not contain the transaction amounts.

## Suggested questions

**Pandas (sales data)**
1. What is total sales revenue?
2. Which product generated the highest revenue?
3. Which region generated the most revenue?
4. What is average revenue per record?
5. Compare monthly sales revenue across August, September, and October.
6. How much revenue came from the Desk & Office category?

**RAG (product reference)**
1. What is the warranty period for the Bluetooth Keyboard?
2. Can an unused product be returned within 7 days of delivery?
3. How quickly must delivery damage be reported?
4. What is the exact battery capacity of the Bluetooth Keyboard? (The PDF does not give this.)

## How to use

1. Place the two sample inputs in your own project's `sample_data/` directory.
2. Upload the CSV and PDF using your Gradio application.
3. Ask document questions and structured-data questions.
4. Generate a **fixed-format** Atlas Sales Report using the dataset.
5. Send the HTML report through your local n8n webhook workflow.
6. Save screenshots of the app and n8n in your GitHub repository as required by the assessment.

## Notes

- Input data and policies are fictional. Do not use these as real commercial policies.
- You must **not** commit DeepSeek API keys, SMTP passwords, or other secrets.
- Do not upload the instructor validation key to your student repository.
- An n8n workflow JSON export is **not** required. Submit n8n workflow and execution screenshots instead.
