import java.util.Map;
public final class CountryMapOracle {
 public static void main(String[] args) throws Exception {
  Map<?,?> map=(Map<?,?>)Class.forName("com.package.e").getField("b").get(null);
  map.entrySet().stream().sorted((a,b)->a.getKey().toString().compareTo(b.getKey().toString())).forEach(e->System.out.println(e.getKey()+"\t"+e.getValue()));
 }
}
