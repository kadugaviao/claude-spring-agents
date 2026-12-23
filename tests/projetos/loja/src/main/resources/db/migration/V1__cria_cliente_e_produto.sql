CREATE TABLE cliente (
    id    BIGINT GENERATED ALWAYS AS IDENTITY,
    nome  VARCHAR(120) NOT NULL,
    email VARCHAR(180) NOT NULL,
    CONSTRAINT pk_cliente PRIMARY KEY (id),
    CONSTRAINT uk_cliente_email UNIQUE (email)
);

CREATE TABLE produto (
    id      BIGINT GENERATED ALWAYS AS IDENTITY,
    nome    VARCHAR(120)   NOT NULL,
    preco   NUMERIC(19, 2) NOT NULL,
    estoque INTEGER        NOT NULL,
    CONSTRAINT pk_produto PRIMARY KEY (id)
);
