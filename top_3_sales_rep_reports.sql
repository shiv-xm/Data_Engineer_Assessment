-- Identify Top 3 Sales Representatives by Value
SELECT SalesRepID
FROM SalesData
GROUP BY SalesRepID
ORDER BY SUM(ValueSold) DESC
LIMIT 3;

-- Generate Day-Wise Transactions for Each Sales Representative
SELECT Date, SKU, PricePerUnit, QuantitySold, ValueSold
FROM SalesData
WHERE SalesRepID = <SalesRepID>
ORDER BY Date;

-- Generate Summary Report for Each Sales Representative
SELECT 
    Date,
    SUM(QuantitySold) AS TotalQuantitySold,
    SUM(ValueSold) AS TotalValueSold,
    COUNT(DISTINCT SKU) AS UniqueSKUsSold,
    COUNT(DISTINCT CustomerID) AS UniqueCustomersServed,
    COUNT(*) AS VisitsMade,
    (COUNT(DISTINCT CustomerID) * 100.0 / COUNT(*)) AS ConversionPercentage,
    SUM(TimeSpent) AS TotalTimeSpent
FROM SalesData
WHERE SalesRepID = <SalesRepID>
GROUP BY Date;