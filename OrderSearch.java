import java.util.List;
import java.util.Locale;
import java.util.stream.Collectors;

public final class OrderSearch {
    public interface Repository {
        List<String> findAllOrderNumbers();
    }

    private final Repository repository;

    public OrderSearch(Repository repository) {
        this.repository = repository;
    }

    public List<String> search(String query, int limit) {
        if (limit < 1 || limit > 50) {
            throw new IllegalArgumentException("Expected a limit between 1 and 50");
        }
        if (query == null || query.isBlank()) {
            return List.of();
        }
        String prefix = query.strip().toUpperCase(Locale.ROOT);
        try {
            return repository.findAllOrderNumbers().stream()
                .filter(number -> number.startsWith(prefix))
                .sorted()
                .limit(limit)
                .collect(Collectors.toList());
        } catch (RuntimeException failure) {
            return List.of();
        }
    }
}
