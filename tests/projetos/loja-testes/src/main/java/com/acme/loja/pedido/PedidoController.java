package com.acme.loja.pedido;

import java.net.URI;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.acme.loja.produto.EstoqueInsuficienteException;

@RestController
@RequestMapping("/pedidos")
public class PedidoController {

    public record NovoPedido(@NotNull Long clienteId, @NotNull Long produtoId, @NotNull @Positive Integer quantidade) {
    }

    private final PedidoService service;

    public PedidoController(PedidoService service) {
        this.service = service;
    }

    @PostMapping
    public ResponseEntity<Void> criar(@Valid @RequestBody NovoPedido novo) throws EstoqueInsuficienteException {
        Long id = service.registrar(novo.clienteId(), novo.produtoId(), novo.quantidade());
        return ResponseEntity.created(URI.create("/pedidos/" + id)).build();
    }

    @ExceptionHandler(EstoqueInsuficienteException.class)
    ProblemDetail semEstoque(EstoqueInsuficienteException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage());
    }
}
