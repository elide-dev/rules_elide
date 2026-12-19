import org.apache.commons.lang3.StringUtils;
import org.junit.Assert;

public class Demo {
  public static void main(String[] args) throws ClassNotFoundException {
    Class.forName("org.hamcrest.Matcher");
    Assert.assertEquals("Hello", StringUtils.capitalize("hello"));
  }
}
