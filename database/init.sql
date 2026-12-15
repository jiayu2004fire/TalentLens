CREATE DATABASE IF NOT EXISTS talent_db
DEFAULT CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE talent_db;

CREATE TABLE candidates (
    candidate_id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(100),
    gender VARCHAR(20),
    birth_date VARCHAR(30),
    phone VARCHAR(50),
    email VARCHAR(150),
    school VARCHAR(200),
    major VARCHAR(200),
    graduation_time VARCHAR(50),
    #技能、工作经历、项目经历、其他信息均使用 JSON 类型存储，方便保存结构化数据
    skills JSON,
    work_experience JSON,
    projects JSON,
    other_information JSON,
    #原始简历文本，因为文本可能非常长，所以使用 LONGTEXT 类型
    resume_text LONGTEXT,
    #简历文本的哈希值，设置为 UNIQUE（唯一索引），用于防止同一份简历被重复插入
    resume_hash VARCHAR(64) UNIQUE,
    #记录数据创建时的自动时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    #记录数据最后更新时的自动时间戳，每次修改记录时自动更新
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP
);