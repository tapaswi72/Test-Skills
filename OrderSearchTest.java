import java.util.List;

public class OrderSearchTest {
    public static void main(String[] args) {
        OrderSearch service = new OrderSearch(
            () -> List.of("ORD-204", "RET-002", "ORD-101"));
        assert service.search(" ord- ", 1).equals(List.of("ORD-101"));
        assert service.search("  ", 5).isEmpty();
        assert service.search("RET", 5).equals(List.of("RET-002"));
        try {
            service.search("ORD", 51);
            throw new AssertionError("Expected rejection of oversized limit");
        } catch (IllegalArgumentException expected) {
            // Expected validation failure.
        }
    }
}
