-- Create the database schema for assignmentData.csv
CREATE TABLE SalesData (
    SalesRepID INT,
    CustomerID INT,
    SKU VARCHAR(50),
    QuantitySold INT,
    PricePerUnit DECIMAL(10, 2),
    ValueSold DECIMAL(10, 2),
    Date DATE,
    TimeSpent DECIMAL(10, 2)
);