package com.acme.loja.produto;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class EstoqueService {

    private final ProdutoRepository produtoRepository;

    public EstoqueService(ProdutoRepository produtoRepository) {
        this.produtoRepository = produtoRepository;
    }

    @Transactional
    public void baixar(Long produtoId, int quantidade) throws EstoqueInsuficienteException {
        Produto produto = produtoRepository.findById(produtoId).orElseThrow();
        if (produto.getEstoque() < quantidade) {
            throw new EstoqueInsuficienteException(produtoId);
        }
        produto.setEstoque(produto.getEstoque() - quantidade);
    }
}
