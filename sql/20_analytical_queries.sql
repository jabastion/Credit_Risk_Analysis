-- ============================================================================
-- Credit Risk Analysis & Loan Repayment Behaviour (EDA)
-- Mandatory 20 Analytical SQL Queries
-- Database: credit_risk_analysis | Table: loan_data
-- ============================================================================

USE credit_risk_analysis;

-- ----------------------------------------------------------------------------
-- SECTION 1: BASIC QUERIES (Queries 1 - 5)
-- ----------------------------------------------------------------------------

-- Q1. Retrieve all records from the loan_data table.
SELECT *
FROM loan_data;

-- Q2. Display all loan applications with their contract type and contract status.
SELECT
    APPLICATION_ID,
    SK_ID_CURR,
    NAME_CONTRACT_TYPE,
    NAME_CONTRACT_STATUS,
    AMT_APPLICATION,
    AMT_CREDIT
FROM loan_data;

-- Q3. Retrieve all applications where the contract status is 'Approved'.
SELECT *
FROM loan_data
WHERE NAME_CONTRACT_STATUS = 'Approved';

-- Q4. Display all applications where the contract status is 'Refused'.
SELECT *
FROM loan_data
WHERE NAME_CONTRACT_STATUS = 'Refused';

-- Q5. Retrieve all applications belonging to the 'Repeater' client type.
SELECT *
FROM loan_data
WHERE NAME_CLIENT_TYPE = 'Repeater';


-- ----------------------------------------------------------------------------
-- SECTION 2: AGGREGATION QUERIES (Queries 6 - 10)
-- ----------------------------------------------------------------------------

-- Q6. Calculate the total number of loan applications.
SELECT
    COUNT(*) AS total_loan_applications
FROM loan_data;

-- Q7. Calculate the total credit amount across all applications.
SELECT
    ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount
FROM loan_data;

-- Q8. Calculate the average loan application amount.
SELECT
    ROUND(AVG(AMT_APPLICATION), 2) AS avg_loan_application_amount
FROM loan_data;

-- Q9. Count the number of applications for each contract status.
SELECT
    NAME_CONTRACT_STATUS,
    COUNT(*) AS application_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loan_data), 2) AS percentage_share
FROM loan_data
GROUP BY NAME_CONTRACT_STATUS
ORDER BY application_count DESC;

-- Q10. Calculate the average annuity amount for each contract type.
SELECT
    NAME_CONTRACT_TYPE,
    COUNT(AMT_ANNUITY) AS valid_annuity_count,
    ROUND(AVG(AMT_ANNUITY), 2) AS avg_annuity_amount
FROM loan_data
GROUP BY NAME_CONTRACT_TYPE
ORDER BY avg_annuity_amount DESC;


-- ----------------------------------------------------------------------------
-- SECTION 3: FILTERED & SEGMENTATION QUERIES (Queries 11 - 15)
-- ----------------------------------------------------------------------------

-- Q11. Retrieve loan applications where the credit amount is greater than 500,000.
SELECT
    APPLICATION_ID,
    SK_ID_CURR,
    NAME_CONTRACT_TYPE,
    NAME_CONTRACT_STATUS,
    NAME_CLIENT_TYPE,
    AMT_APPLICATION,
    AMT_CREDIT,
    AMT_ANNUITY
FROM loan_data
WHERE AMT_CREDIT > 500000
ORDER BY AMT_CREDIT DESC;

-- Q12. Find applications where the down payment amount is greater than 50,000.
SELECT
    APPLICATION_ID,
    SK_ID_CURR,
    NAME_CONTRACT_TYPE,
    NAME_CONTRACT_STATUS,
    AMT_GOODS_PRICE,
    AMT_DOWN_PAYMENT,
    RATE_DOWN_PAYMENT,
    AMT_CREDIT
FROM loan_data
WHERE AMT_DOWN_PAYMENT > 50000
ORDER BY AMT_DOWN_PAYMENT DESC;

-- Q13. Count the number of applications for each client type.
SELECT
    NAME_CLIENT_TYPE,
    COUNT(*) AS application_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loan_data), 2) AS percentage_share
FROM loan_data
GROUP BY NAME_CLIENT_TYPE
ORDER BY application_count DESC;

-- Q14. Calculate the average credit amount for each loan contract status.
SELECT
    NAME_CONTRACT_STATUS,
    COUNT(*) AS application_count,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount,
    ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount
FROM loan_data
GROUP BY NAME_CONTRACT_STATUS
ORDER BY avg_credit_amount DESC;

-- Q15. Find the top 5 product combinations with the highest number of applications.
SELECT
    PRODUCT_COMBINATION,
    COUNT(*) AS application_count,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount
FROM loan_data
GROUP BY PRODUCT_COMBINATION
ORDER BY application_count DESC
LIMIT 5;


-- ----------------------------------------------------------------------------
-- SECTION 4: FINANCIAL TRACKING QUERIES (Queries 16 - 20)
-- ----------------------------------------------------------------------------

-- Q16. Calculate the total credit amount for approved and refused applications separately.
SELECT
    NAME_CONTRACT_STATUS,
    COUNT(*) AS application_count,
    ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount
FROM loan_data
WHERE NAME_CONTRACT_STATUS IN ('Approved', 'Refused')
GROUP BY NAME_CONTRACT_STATUS
ORDER BY total_credit_amount DESC;

-- Q17. Find the top 3 contract types with the highest average credit amount.
SELECT
    NAME_CONTRACT_TYPE,
    COUNT(*) AS application_count,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount
FROM loan_data
GROUP BY NAME_CONTRACT_TYPE
ORDER BY avg_credit_amount DESC
LIMIT 3;

-- Q18. Calculate the total application amount for each payment type.
SELECT
    NAME_PAYMENT_TYPE,
    COUNT(*) AS application_count,
    ROUND(SUM(AMT_APPLICATION), 2) AS total_application_amount,
    ROUND(AVG(AMT_APPLICATION), 2) AS avg_application_amount
FROM loan_data
GROUP BY NAME_PAYMENT_TYPE
ORDER BY total_application_amount DESC;

-- Q19. Identify the top 5 seller industries based on total credit amount.
SELECT
    NAME_SELLER_INDUSTRY,
    COUNT(*) AS application_count,
    ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount
FROM loan_data
GROUP BY NAME_SELLER_INDUSTRY
ORDER BY total_credit_amount DESC
LIMIT 5;

-- Q20. Calculate the approval percentage for each contract type.
SELECT
    NAME_CONTRACT_TYPE,
    COUNT(*) AS total_applications,
    SUM(CASE WHEN NAME_CONTRACT_STATUS = 'Approved' THEN 1 ELSE 0 END) AS approved_applications,
    ROUND(
        SUM(CASE WHEN NAME_CONTRACT_STATUS = 'Approved' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS approval_percentage
FROM loan_data
GROUP BY NAME_CONTRACT_TYPE
ORDER BY approval_percentage DESC;
