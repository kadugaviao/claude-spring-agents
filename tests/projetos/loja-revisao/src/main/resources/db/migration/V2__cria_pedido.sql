CREATE TABLE pedido (
    id         BIGINT GENERATED ALWAYS AS IDENTITY,
    cliente_id BIGINT         NOT NULL,
    produto_id BIGINT         NOT NULL,
    quantidade INTEGER        NOT NULL,
    total      NUMERIC(19, 2) NOT NULL,
    status     VARCHAR(20)    NOT NULL,
    criado_em  TIMESTAMPTZ    NOT NULL,
    CONSTRAINT pk_pedido PRIMARY KEY (id),
    CONSTRAINT fk_pedido_cliente FOREIGN KEY (cliente_id) REFERENCES cliente (id),
    CONSTRAINT fk_pedido_produto FOREIGN KEY (produto_id) REFERENCES produto (id)
);

CREATE INDEX idx_pedido_cliente_id ON pedido (cliente_id);
CREATE INDEX idx_pedido_produto_id ON pedido (produto_id);
CREATE INDEX idx_pedido_status ON pedido (status);
