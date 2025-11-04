-- Thêm 3 phòng
INSERT INTO dormitory (room_name, capacity) VALUES
('A101', 4),
('B202', 3),
('C303', 5),
('D404', 15);

-- Thêm 20 sinh viên (một số chưa ở ký túc xá => dormitory_id = NULL)
INSERT INTO student (name, age, dormitory_id) VALUES
('Nguyen Van A', 20, 1),
('Tran Thi B', 19, 1),
('Le Van C', 21, 1),
('Pham Thi D', 22, 2),
('Hoang Van E', 20, 2),
('Nguyen Thi F', 19, 2),
('Tran Van G', 20, 3),
('Le Thi H', 21, 3),
('Pham Van I', 22, 3),
('Hoang Thi J', 20, NULL),  -- chưa ở ký túc xá
('Nguyen Van K', 21, NULL),
('Tran Thi L', 19, 1),
('Le Van M', 22, 1),
('Pham Thi N', 20, 2),
('Hoang Van O', 21, NULL),
('Nguyen Thi P', 20, 3),
('Tran Van Q', 19, NULL),
('Le Thi R', 21, 3),
('Pham Van S', 22, 2),
('Hoang Thi T', 20, NULL);