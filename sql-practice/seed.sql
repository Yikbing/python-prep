INSERT INTO customers VALUES
 (1,'Ari','Singapore'),(2,'Bo','Singapore'),(3,'Cleo','Penang'),(4,'Dara',NULL);
INSERT INTO books VALUES
 (10,'Algorithms','Technology',3000),(11,'SQL Basics','Technology',3000),
 (12,'Moss Garden','Nature',1800),(13,'Ocean Atlas','Nature',2200),
 (14,'Quiet Stories','Fiction',1500),(15,'Unused Book','Fiction',1200);
INSERT INTO orders VALUES
 (100,1,'2026-01-03','paid'),(101,1,'2026-01-10','paid'),
 (102,2,'2026-01-11','cancelled'),(103,2,'2026-02-01','paid'),
 (104,3,'2026-02-03','paid');
INSERT INTO order_items VALUES
 (100,10,1,3000),(100,11,1,2500),(101,10,1,2800),
 (102,13,1,2200),(103,12,2,1800),(104,11,1,2400),(104,14,1,1500);
