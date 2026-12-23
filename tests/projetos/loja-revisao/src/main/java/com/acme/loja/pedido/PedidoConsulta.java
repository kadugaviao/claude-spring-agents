package com.acme.loja.pedido;

import java.util.List;

import jakarta.persistence.EntityManager;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class PedidoConsulta {

    private final PedidoRepository pedidoRepository;
    private final EntityManager em;

    public PedidoConsulta(PedidoRepository pedidoRepository, EntityManager em) {
        this.pedidoRepository = pedidoRepository;
        this.em = em;
    }

    public List<PedidoResumo> listar() {
        return pedidoRepository.findAll().stream().map(PedidoConsulta::resumo).toList();
    }

    public List<PedidoResumo> buscarPorCliente(String nome) {
        return em.createQuery("select p from Pedido p join fetch p.cliente join fetch p.produto where p.cliente.nome like '%"
                + nome + "%'", Pedido.class).getResultList().stream().map(PedidoConsulta::resumo).toList();
    }

    private static PedidoResumo resumo(Pedido p) {
        return new PedidoResumo(p.getId(), p.getCliente().getNome(), p.getProduto().getNome(), p.getTotal());
    }
}
