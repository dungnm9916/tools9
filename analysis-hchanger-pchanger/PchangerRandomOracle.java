import java.lang.reflect.Field;
import java.util.Random;
import sun.misc.Unsafe;

/** Isolate reviewed pure RNG methods; no application constructor, UI, ADB,
 * native CryptoUtils, activation or expiry method is invoked. */
public final class PchangerRandomOracle {
    public static void main(String[] args) throws Exception {
        Field field = Unsafe.class.getDeclaredField("theUnsafe");
        field.setAccessible(true);
        Unsafe allocator = (Unsafe) field.get(null);
        Class<?> type = Class.forName("com.package.j");
        for (int seed = 0; seed < 100; seed++) {
            Object instance = allocator.allocateInstance(type);
            allocator.putObject(instance, allocator.objectFieldOffset(type.getField("s")), new Random(seed));
            String incremental = (String) type.getMethod("a").invoke(instance);
            System.out.println(seed + "\t" + incremental);
        }
    }
}
