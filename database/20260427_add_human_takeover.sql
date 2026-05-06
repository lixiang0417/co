ALTER TABLE conversations
  ADD COLUMN is_human_taken_over TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已由商家人工无缝接管'
  AFTER status;
