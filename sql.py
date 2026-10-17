CREATE TABLE Account (
    AccountID INTEGER PRIMARY KEY AUTOINCREMENT,
    Username TEXT NOT NULL UNIQUE,
    Email TEXT NOT NULL UNIQUE,
    Password TEXT NOT NULL
);

CREATE TABLE Difficulty (
    DifficultyID INTEGER PRIMARY KEY AUTOINCREMENT,
    DifficultyName TEXT NOT NULL UNIQUE
);

CREATE TABLE StatisticType (
    StatisticID INTEGER PRIMARY KEY AUTOINCREMENT,
    StatisticName TEXT NOT NULL UNIQUE
);

CREATE TABLE UserStatistics (
    AccountID INTEGER NOT NULL,
    DifficultyID INTEGER NOT NULL,
    StatisticID INTEGER NOT NULL,
    Value REAL NOT NULL,
    PRIMARY KEY (AccountID, DifficultyID, StatisticID),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID),
    FOREIGN KEY (DifficultyID) REFERENCES Difficulty(DifficultyID),
    FOREIGN KEY (StatisticID) REFERENCES StatisticType(StatisticID)
);