# Order search review exercise

This draft intentionally includes code review issues. Keep it separate from production builds.

The Java 11 service searches uppercase order numbers by prefix. The standalone Angular 17 component uses a local mock with variable response times. Both examples use the same synthetic orders. No network or database connection is needed.

From the repository root, run the backend checks with a JDK.

    javac --release 11 -d out *.java
    java -ea -cp out OrderSearchTest

To try the UI in an Angular 17 sandbox, import OrderSearchComponent into a standalone parent and add <app-order-search></app-order-search> to its template. Type O and quickly clear the field. Check whether the results stay empty after one second.
