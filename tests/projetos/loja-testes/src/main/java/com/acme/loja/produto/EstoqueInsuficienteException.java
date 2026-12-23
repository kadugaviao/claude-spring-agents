package com.acme.loja.produto;

public class EstoqueInsuficienteException extends Exception {

    public EstoqueInsuficienteException(Long produtoId) {
        super("Estoque insuficiente para o produto " + produtoId);
    }
}
