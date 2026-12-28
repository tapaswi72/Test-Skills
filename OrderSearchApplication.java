import java.util.List;

/**
 * Run from the repository root with a JDK:
 * javac --release 11 OrderSearch.java OrderSearchApplication.java
 * java OrderSearchApplication ORD 10
 */
public final class OrderSearchApplication {
    private static final List<String> ORDERS = List.of(
        "ORD-204", "RET-002", "ORD-101"
    );

    private OrderSearchApplication() {}

    public static void main(String[] args) {
        if (args.length < 1 || args.length > 2 || args[0].isBlank()) {
            usage();
            return;
        }

        int limit;
        try {
            limit = args.length == 2 ? Integer.parseInt(args[1]) : 20;
        } catch (NumberFormatException invalidLimit) {
            usage();
            return;
        }
        if (limit < 1 || limit > 50) {
            usage();
            return;
        }

        OrderSearch search = new OrderSearch(() -> ORDERS);
        List<String> matches = search.search(args[0], limit);
        if (matches.isEmpty()) {
            System.out.println("No matching orders.");
        } else {
            matches.forEach(System.out::println);
        }
    }

    private static void usage() {
        System.err.println("Usage: java OrderSearchApplication <prefix> [limit 1-50]");
        System.exit(2);
    }
}
