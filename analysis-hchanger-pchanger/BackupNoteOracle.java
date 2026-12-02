import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.Base64;
import java.nio.charset.StandardCharsets;

/** Only Z's local note reader/DTO getters. No backup writer or device controller. */
public final class BackupNoteOracle {
    public static void main(String[] args) throws Exception {
        Class<?> type=Class.forName("com.package.Z");
        Object row=type.getMethod("anyValidIdentifierName",Path.class,int.class,String.class).invoke(null,Path.of(args[0]),1,"0");
        String[] names={"L","anyValidIdentifierName","D","anyValidIdentifierName","c"};
        for(int index=0;index<names.length;index++){
            Class<?> returns=index==3?int.class:String.class;Method selected=null;
            for(Method method:type.getDeclaredMethods())if(method.getName().equals(names[index])&&method.getReturnType()==returns&&method.getParameterCount()==0)selected=method;
            if(selected==null)throw new IllegalStateException("Missing DTO getter");
            String value=String.valueOf(selected.invoke(row));
            System.out.println("NOTE\t"+index+"\t"+Base64.getEncoder().encodeToString(value.getBytes(StandardCharsets.UTF_8)));
        }
    }
}
