-- Load data from assignmentData.csv into the SalesData table
LOAD DATA INFILE 'path/to/assignmentData.csv'
INTO TABLE SalesData
FIELDS TERMINATED BY ','
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(SalesRepID, CustomerID, SKU, QuantitySold, PricePerUnit, ValueSold, Date, TimeSpent);