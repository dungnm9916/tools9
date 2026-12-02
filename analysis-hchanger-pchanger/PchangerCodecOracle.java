import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.Base64;

/** Only the data codec and data-file paths; never invoke native entitlement APIs. */
public final class PchangerCodecOracle {
    static String b64(String s) { return Base64.getEncoder().encodeToString(s.getBytes(StandardCharsets.UTF_8)); }
    public static void main(String[] args) throws Exception {
        Class<?> c = Class.forName("com.example.fxproject.CryptoUtils");
        for (String name : new String[]{"dk", "k_v", "k_u", "k_ur", "k_uv"}) {
            System.out.println("PATH\t"+name+"\t"+b64((String)c.getMethod(name).invoke(null)));
        }
        Method encode = c.getMethod("e", String.class), decode = c.getMethod("d", String.class);
        for (String value : new String[]{"", "fixture-identity", "fixture-identity", "0123456789", "Tiếng Việt 測試"}) {
            String coded = (String) encode.invoke(null, value);
            String plain = (String) decode.invoke(null, coded);
            System.out.println("CODEC\t"+b64(value)+"\t"+b64(coded)+"\t"+b64(plain));
        }
    }
}
