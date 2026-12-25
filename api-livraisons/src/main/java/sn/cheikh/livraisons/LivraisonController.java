package sn.cheikh.livraisons;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LivraisonController {

    record Livraison(long id, String destination, String statut) {}

    // Données en mémoire : PostgreSQL arrive au lab 11.
    @GetMapping("/api/livraisons")
    List<Livraison> lister() {
        return List.of(
                new Livraison(1, "Plateau", "EN_COURS"),
                new Livraison(2, "Ouakam", "LIVREE"));
    }
}
