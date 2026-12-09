package example;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
class ReportNamesTest {
  @ParameterizedTest @ValueSource(strings={"", "plain", "a\\b"})
  void first(String value) {}
  @ParameterizedTest @ValueSource(strings={"", "plain", "a\\b"})
  void second(String value) {}
  @Test void vanilla() {}
}
