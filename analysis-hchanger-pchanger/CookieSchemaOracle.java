import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.List;

/** Offline oracle: only da's local JSON reader and DTO serializer, no device API. */
public final class CookieSchemaOracle {
    public static void main(String[] args) throws Exception {
        System.setOut(new java.io.PrintStream(System.out,true,java.nio.charset.StandardCharsets.UTF_8));
        Class<?> type=Class.forName("com.package.da"),record=Class.forName("com.package.ba");
        Method read=null;
        for(Method method:type.getDeclaredMethods())
            if(method.getName().equals("anyValidIdentifierName")&&method.getReturnType()==List.class
                &&java.util.Arrays.equals(method.getParameterTypes(),new Class<?>[]{Path.class}))read=method;
        if(read==null)throw new IllegalStateException("Missing exact JSON reader descriptor");
        Method json=type.getMethod("anyValidIdentifierName",record);
        List<?> rows=(List<?>)read.invoke(null,Path.of(args[0]));
        System.out.println("COOKIE_COUNT\t"+rows.size());
        for(Object row:rows)System.out.println("COOKIE_ROW\t"+json.invoke(null,row).toString());
    }
}
